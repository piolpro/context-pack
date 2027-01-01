import argparse
import json
import sys
from pathlib import Path
from .core import pack


def main(argv=None):
    parser = argparse.ArgumentParser(prog="context-pack")
    sub = parser.add_subparsers(dest="command", required=True)
    pack_cmd = sub.add_parser("pack")
    pack_cmd.add_argument("root")
    pack_cmd.add_argument("--budget", type=int, default=12000)
    pack_cmd.add_argument("--max-file-tokens", type=int, default=4000)
    pack_cmd.add_argument("--output")
    pack_cmd.add_argument("--manifest")
    args = parser.parse_args(argv)
    result = pack(args.root, args.budget, args.max_file_tokens, (args.output, args.manifest))
    if args.output:
        Path(args.output).write_text(result["text"], encoding="utf-8")
    else:
        print(result["text"])
    if args.manifest:
        Path(args.manifest).write_text(json.dumps(result["manifest"], indent=2) + "\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    sys.exit(main())
