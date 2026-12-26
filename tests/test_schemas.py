import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).parent.parent


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class SchemaTests(unittest.TestCase):
    def test_policy_fixture_matches_schema(self):
        schema = load("schemas/parity-policy.schema.json")
        instance = load("config/parity-policy.json")
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(instance)

    def test_valid_snapshot_fixture_matches_schema(self):
        schema = load("schemas/parity-snapshot.schema.json")
        instance = load("tests/fixtures/gitlab-parity-example.json")
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(instance)

    def test_gitlab_adapter_is_immutable_pinned_and_fail_closed(self):
        adapter = load("adapters/git-platforms/gitlab/adapter.json")
        self.assertEqual(adapter["source"]["branch"], "unified/osp-ooc-global-root")
        self.assertEqual(adapter["source"]["immutable_commit"],
                         "d971d675635b4ecea1bc2d84722bbe9161cb3d75")
        self.assertTrue(adapter["trust"]["source_commit_sha_verified"])
        self.assertFalse(adapter["execution"]["enabled"])
        self.assertTrue(adapter["execution"]["read_only"])
        self.assertEqual(adapter["enabled_capabilities"], ["offline_fixture_analysis"])\n        self.assertFalse(adapter["execution"]["dry_run_only"] is False)
        self.assertIn("credential_access", adapter["disabled_capabilities"])
        self.assertIn("repository_write", adapter["disabled_capabilities"])
        self.assertIn("pipeline_dispatch", adapter["disabled_capabilities"])


if __name__ == "__main__":
    unittest.main()
