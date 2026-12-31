import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cjk_space.cli import main


class CliTests(unittest.TestCase):
    def test_stdin_to_stdout(self):
        old_stdin = sys.stdin
        sys.stdin = io.StringIO("使用Python")
        try:
            with redirect_stdout(io.StringIO()) as out:
                code = main([])
        finally:
            sys.stdin = old_stdin
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), "使用 Python")

    def test_check_reports_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.md"
            path.write_text("使用Python", encoding="utf-8")
            with redirect_stdout(io.StringIO()) as out:
                code = main(["--check", str(path)])
            self.assertEqual(code, 1)
            self.assertIn("a.md", out.getvalue())
            self.assertEqual(path.read_text(encoding="utf-8"), "使用Python")

    def test_check_clean_file_returns_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.md"
            path.write_text("使用 Python", encoding="utf-8")
            with redirect_stdout(io.StringIO()) as out:
                code = main(["--check", str(path)])
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue(), "")

    def test_in_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.md"
            path.write_text("中文abc", encoding="utf-8")
            code = main(["-i", str(path)])
            self.assertEqual(code, 0)
            self.assertEqual(path.read_text(encoding="utf-8"), "中文 abc")

    def test_directory_skips_non_text_suffixes(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "a.md"
            md.write_text("中文abc", encoding="utf-8")
            py = Path(tmp) / "b.py"
            py.write_text("中文abc", encoding="utf-8")
            code = main(["-i", tmp])
            self.assertEqual(code, 0)
            self.assertEqual(md.read_text(encoding="utf-8"), "中文 abc")
            self.assertEqual(py.read_text(encoding="utf-8"), "中文abc")

    def test_directory_skips_hidden_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            hidden = Path(tmp) / ".git"
            hidden.mkdir()
            md = hidden / "a.md"
            md.write_text("中文abc", encoding="utf-8")
            code = main(["-i", tmp])
            self.assertEqual(code, 0)
            self.assertEqual(md.read_text(encoding="utf-8"), "中文abc")

    def test_diff_does_not_modify_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.md"
            path.write_text("中文abc", encoding="utf-8")
            with redirect_stdout(io.StringIO()) as out:
                code = main(["--diff", str(path)])
            self.assertEqual(code, 0)
            self.assertIn("-中文abc", out.getvalue())
            self.assertIn("+中文 abc", out.getvalue())
            self.assertEqual(path.read_text(encoding="utf-8"), "中文abc")


if __name__ == "__main__":
    unittest.main()
