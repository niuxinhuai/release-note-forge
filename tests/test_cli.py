import json
import unittest

from release_note_forge.__main__ import release_data, render, resolve_revision_range


class ReleaseNoteForgeTest(unittest.TestCase):
    def test_categorizes_changes(self):
        data = release_data("feat: add login\nfix: prevent crash", "opensource")
        self.assertEqual(data["count"], 2)
        self.assertEqual(data["changes"]["Features"], ["add login"])
        self.assertEqual(json.loads(json.dumps(data))["style"], "opensource")

    def test_render_contains_style(self):
        self.assertIn("Style: internal", render("docs: update guide", "internal"))

    def test_resolve_revision_range_from_since_tag(self):
        self.assertEqual(resolve_revision_range("v1.0.0", None), "v1.0.0..HEAD")
        self.assertEqual(resolve_revision_range(None, "main..HEAD"), "main..HEAD")


if __name__ == "__main__":
    unittest.main()
