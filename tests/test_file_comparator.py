
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from analyzer.file_comparator import compare_projects


class TestFileComparator(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.base = Path(self.temp_dir.name)

        self.old_folder = self.base / "old"
        self.new_folder = self.base / "new"

        self.old_folder.mkdir()
        self.new_folder.mkdir()

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_file(self, folder, filename, content):
        file_path = folder / filename
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")

    def test_added_file(self):
        self.create_file(self.new_folder, "new.py", "print('new')")

        result = compare_projects(self.old_folder, self.new_folder)

        self.assertEqual(result["added"], ["new.py"])

    def test_deleted_file(self):
        self.create_file(self.old_folder, "old.py", "print('old')")

        result = compare_projects(self.old_folder, self.new_folder)

        self.assertEqual(result["deleted"], ["old.py"])

    def test_modified_file_and_diff(self):
        self.create_file(self.old_folder, "app.py", "print('old')")
        self.create_file(self.new_folder, "app.py", "print('new')")

        result = compare_projects(self.old_folder, self.new_folder)

        self.assertEqual(result["modified"], ["app.py"])
        self.assertIn("app.py", result["diffs"])
        self.assertTrue(
            any(line.startswith("-") for line in result["diffs"]["app.py"])
        )
        self.assertTrue(
            any(line.startswith("+") for line in result["diffs"]["app.py"])
        )

    def test_unchanged_file(self):
        content = "print('same')"
        self.create_file(self.old_folder, "same.py", content)
        self.create_file(self.new_folder, "same.py", content)

        result = compare_projects(self.old_folder, self.new_folder)

        self.assertEqual(result["unchanged"], ["same.py"])

    def test_ignored_directories(self):
        self.create_file(self.old_folder, ".venv/lib.py", "print('old')")
        self.create_file(self.new_folder, ".venv/lib.py", "print('new')")

        self.create_file(
            self.old_folder, "__pycache__/cache.py", "print('old')"
        )
        self.create_file(
            self.new_folder, "__pycache__/cache.py", "print('new')"
        )

        result = compare_projects(self.old_folder, self.new_folder)

        self.assertEqual(result["modified"], [])
        self.assertEqual(result["added"], [])
        self.assertEqual(result["deleted"], [])


if __name__ == "__main__":
    unittest.main()
