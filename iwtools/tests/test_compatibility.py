import unittest
import warnings
from pathlib import Path

from gui.scores import scores


class TestPythonCompatibility(unittest.TestCase):

    def test_source_compilation(self):
        root = Path(__file__).resolve().parents[1]

        for path in sorted(root.rglob("*.py")):
            with self.subTest(path=path.relative_to(root)):
                with warnings.catch_warnings():
                    warnings.simplefilter("error", SyntaxWarning)
                    compile(path.read_bytes(), str(path), "exec")

    def test_score_banners(self):
        self.assertEqual(
            set(scores),
            {"a+", "a", "a-", "b+", "b", "b-", "c+", "c", "c-", "f", "n"},
        )

        for grade, banner in scores.items():
            with self.subTest(grade=grade):
                self.assertEqual(len(banner), 6)
                self.assertTrue(all(len(line) == 14 for line in banner))

    def test_score_backslashes(self):
        self.assertEqual(scores["a+"][1], r"    /\    _   ")
        self.assertEqual(scores["a+"][5], r"/_/    \_\    ")
        self.assertEqual(scores["n"][5], r"   |_| \_|    ")


if __name__ == "__main__":
    unittest.main()
