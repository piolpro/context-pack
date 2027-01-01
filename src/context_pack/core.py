import fnmatch
import os

TEXT_EXTENSIONS = {".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".md", ".txt", ".toml", ".yaml", ".yml", ".rs", ".go", ".java", ".c", ".h", ".cpp", ".cs", ".sh", ".ps1"}
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "dist", "build", "target", ".venv", "venv", "__pycache__", ".pytest_cache", "coverage"}
SKIP_PATTERNS = ("*.min.js", "*.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "*.png", "*.jpg", "*.ico", "*.woff*", "*.zip")


def estimate_tokens(text):
    return max(1, (len(text) + 3) // 4) if text else 0


def is_probably_binary(data):
    return b"\0" in data[:2048]


def iter_files(root, exclude=()):
    excluded = {os.path.realpath(p) for p in exclude if p is not None}
    root = os.path.abspath(root)
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if any(fnmatch.fnmatch(name, pattern) for pattern in SKIP_PATTERNS):
                continue
            path = os.path.join(current, name)
            if os.path.islink(path) or not os.path.isfile(path) or os.path.realpath(path) in excluded:
                continue
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            if os.path.splitext(name)[1].lower() in TEXT_EXTENSIONS or name in {"Dockerfile", "Makefile"}:
                yield rel, path


def score_path(rel):
    score = 0
    lowered = rel.lower()
    if lowered.startswith(("src/", "app/", "lib/")):
        score -= 20
    if os.path.basename(lowered) in {"readme.md", "pyproject.toml", "package.json"}:
        score -= 10
    if "test" in lowered or "docs/" in lowered:
        score += 10
    return score, rel


def select_files(root, budget, max_file_tokens=None, exclude=()):
    candidates = []
    for rel, path in iter_files(root, exclude):
        with open(path, "rb") as handle:
            data = handle.read()
        if is_probably_binary(data):
            continue
        text = data.decode("utf-8", "replace")
        tokens = estimate_tokens(text)
        if max_file_tokens and tokens > max_file_tokens:
            text = text[:max_file_tokens * 4]
            tokens = estimate_tokens(text)
        candidates.append({"path": rel, "text": text, "tokens": tokens})
    candidates.sort(key=lambda item: score_path(item["path"]))
    selected = []
    used = 0
    for item in candidates:
        if used + item["tokens"] > budget:
            continue
        selected.append(item)
        used += item["tokens"]
    return selected, used


def pack(root, budget=12000, max_file_tokens=4000, exclude=()):
    selected, used = select_files(root, budget, max_file_tokens, exclude)
    chunks = []
    for item in selected:
        chunks.append("\n\n## File: {}\n\n```\n{}\n```".format(item["path"], item["text"].rstrip()))
    manifest = {"root": os.path.abspath(root), "budget": budget, "estimated_tokens": used, "files": [{"path": x["path"], "tokens": x["tokens"]} for x in selected]}
    return {"text": "".join(chunks).lstrip(), "manifest": manifest}
