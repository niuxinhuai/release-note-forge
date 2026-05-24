import json
import unittest

from release_note_forge.__main__ import release_data, render


class ReleaseNoteForgeTest(unittest.TestCase):
    def test_categorizes_changes(self):
        data = release_data("feat: add login\nfix: prevent crash", "opensource")
        self.assertEqual(data["count"], 2)
        self.assertEqual(data["changes"]["Features"], ["add login"])
        self.assertEqual(json.loads(json.dumps(data))["style"], "opensource")

    def test_render_contains_style(self):
        self.assertIn("Style: internal", render("docs: update guide", "internal"))


if __name__ == "__main__":
    unittest.main()
