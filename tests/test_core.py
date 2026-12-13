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

if __name__ == "__main__":
    unittest.main()
