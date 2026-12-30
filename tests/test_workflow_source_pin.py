import unittest
from pathlib import Path


ROOT = Path(__file__).parent.parent


class WorkflowSourcePinTests(unittest.TestCase):
    def test_validation_downloads_the_triggering_commit(self):
        workflow = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        self.assertIn("/tarball/${GITHUB_SHA}", workflow)
        self.assertNotIn("/tarball/dev/gitlab-first-parity-foundation", workflow)

    def test_validation_workflow_keeps_read_only_permissions(self):
        workflow = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        self.assertIn("permissions:\n  contents: read", workflow)


if __name__ == "__main__":
    unittest.main()
