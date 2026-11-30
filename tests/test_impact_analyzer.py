
import unittest
from analyzer.impact_analyzer import find_affected_files, get_module_paths


class TestImpactAnalyzer(unittest.TestCase):

    def test_direct_dependency(self):
        dependencies = {
            "utils.py": [],
            "app.py": ["utils"]
        }

        result = find_affected_files(["utils.py"], dependencies)

        self.assertEqual(result, ["app.py"])

    def test_transitive_dependency(self):
        dependencies = {
            "utils.py": [],
            "service.py": ["utils"],
            "app.py": ["service"]
        }

        result = find_affected_files(["utils.py"], dependencies)

        self.assertEqual(result, ["app.py", "service.py"])

    def test_src_package_module_paths(self):
        result = get_module_paths("src/click/core.py")

        self.assertIn("click.core", result)
        self.assertIn("src.click.core", result)


if __name__ == "__main__":
    unittest.main()
