
import unittest
from analyzer.test_recommender import generate_test_recommendations


class TestRecommendations(unittest.TestCase):

    def test_changed_files_recommendations(self):
        results = {
            "added": ["new.py"],
            "modified": ["app.py"],
            "deleted": ["old.py"],
            "affected_files": ["client.py"]
        }

        output = generate_test_recommendations(results)

        self.assertEqual(len(output), 5)
        self.assertEqual(output[0]["type"], "New File")
        self.assertEqual(output[1]["type"], "Modified File")
        self.assertEqual(output[2]["type"], "Deleted File")
        self.assertEqual(output[3]["type"], "Affected File")
        self.assertEqual(output[4]["type"], "General Test")

    def test_no_changes(self):
        results = {
            "added": [],
            "modified": [],
            "deleted": [],
            "affected_files": []
        }

        output = generate_test_recommendations(results)

        self.assertEqual(len(output), 1)
        self.assertIn("No Python file changes", output[0]["test"])


if __name__ == "__main__":
    unittest.main()
