import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from context_pack.core import estimate_tokens, pack, select_files

class ContextTests(unittest.TestCase):
    def test_estimate_tokens(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(estimate_tokens("abcd"), 1)

    def test_pack_respects_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.py").write_text("a" * 400, encoding="utf-8")
            Path(tmp, "b.py").write_text("b" * 400, encoding="utf-8")
            result = pack(tmp, budget=120)
            self.assertLessEqual(result["manifest"]["estimated_tokens"], 120)
            self.assertTrue(result["manifest"]["files"])

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.py").write_text("print('x')\n", encoding="utf-8")
            self.assertEqual(pack(tmp, 100)["text"], pack(tmp, 100)["text"])

    def test_repeat_pack_excludes_outputs(self):
        from context_pack.cli import main
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "keep.py").write_text("print(1)")
            out, manifest = Path(tmp, "bundle.md"), Path(tmp, "manifest.json")
            args = ["pack", tmp, "--output", str(out), "--manifest", str(manifest)]
            main(args)
            before = out.read_bytes(), manifest.read_bytes()
            main(args)
            self.assertEqual(before, (out.read_bytes(), manifest.read_bytes()))

if __name__ == "__main__":
    unittest.main()
