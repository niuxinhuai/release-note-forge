import json
import unittest

from release_note_forge.__main__ import prepend_changelog, release_data, render, resolve_revision_range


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

    def test_prepend_changelog_inserts_latest_section(self):
        existing = "# Changelog\n\n## 0.0.1\n\n- old\n"
        updated = prepend_changelog(existing, "0.1.0", "- new\n")
        self.assertIn("## 0.1.0", updated)
        self.assertLess(updated.index("## 0.1.0"), updated.index("## 0.0.1"))


if __name__ == "__main__":
    unittest.main()
