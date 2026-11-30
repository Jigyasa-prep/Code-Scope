
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from analyzer.dependency_analyzer import analyze_dependencies


class TestDependencies(unittest.TestCase):

    def test_imports(self):
        with TemporaryDirectory() as temp:
            Path(temp, "app.py").write_text(
                "import os\nfrom flask import Flask",
                encoding="utf-8"
            )
            result = analyze_dependencies(temp)
            self.assertIn("os", result["app.py"])
            self.assertIn("flask", result["app.py"])

    def test_relative_import(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp, "package")
            folder.mkdir()
            Path(folder, "app.py").write_text(
                "from .utils import helper",
                encoding="utf-8"
            )
            result = analyze_dependencies(temp)
            self.assertIn("package.utils", result["package/app.py"])

    def test_ignored_folder(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp, ".venv")
            folder.mkdir()
            Path(folder, "test.py").write_text("import os")
            self.assertEqual(analyze_dependencies(temp), {})

    def test_syntax_error(self):
        with TemporaryDirectory() as temp:
            Path(temp, "broken.py").write_text(
                "def hello(:\n pass",
                encoding="utf-8"
            )
            errors = []
            result = analyze_dependencies(temp, errors)
            self.assertEqual(result["broken.py"], [])
            self.assertEqual(len(errors), 1)


if __name__ == "__main__":
    unittest.main()
