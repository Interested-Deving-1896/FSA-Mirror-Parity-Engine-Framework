import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from fsa_mpef.reconciliation import create_reconciliation_plan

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

    def test_reconciliation_plan_schema_and_fixtures(self):
        schema = load("schemas/reconciliation-plan.schema.json")
        Draft202012Validator.check_schema(schema)
        report = load("tests/fixtures/reconciliation-divergent-report.json")
        plan = create_reconciliation_plan([report])
        Draft202012Validator(schema).validate(plan)
        self.assertEqual(plan["actions"], [])
        self.assertFalse(plan["apply_capable"])

    def test_global_authorization_decision_schema_and_denied_fixture(self):
        schema = load("schemas/global-authorization-decision.schema.json")
        fixture = load("tests/fixtures/global-authorization-denied.json")
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(fixture)
        self.assertEqual(fixture["policy"]["issue"], 1011)
        self.assertEqual(fixture["decision"], "deny")
        self.assertEqual(fixture["operation"]["scope"]["direction"], "source_to_destination")
        self.assertEqual(fixture["operation"]["platform"]["provider"], "gitlab")
        self.assertEqual(fixture["operation"]["scope"]["destination"]["provider"], "github")

    def test_global_authorization_schema_rejects_ambiguous_or_broadened_decision(self):
        schema = load("schemas/global-authorization-decision.schema.json")
        fixture = load("tests/fixtures/global-authorization-denied.json")
        fixture["operation"]["scope"]["direction"] = "unrestricted"
        with self.assertRaises(Exception):
            Draft202012Validator(schema).validate(fixture)
        fixture = load("tests/fixtures/global-authorization-denied.json")
        fixture["operation"]["plan_sha256"] = "not-a-digest"
        with self.assertRaises(Exception):
            Draft202012Validator(schema).validate(fixture)

    def test_gitlab_adapter_is_immutable_pinned_and_fail_closed(self):
        adapter = load("adapters/git-platforms/gitlab/adapter.json")
        self.assertEqual(adapter["source"]["branch"], "unified/osp-ooc-global-root")
        self.assertEqual(adapter["source"]["immutable_commit"],
                         "d971d675635b4ecea1bc2d84722bbe9161cb3d75")
        self.assertTrue(adapter["trust"]["source_commit_sha_verified"])
        self.assertFalse(adapter["execution"]["enabled"])
        self.assertTrue(adapter["execution"]["read_only"])
        self.assertTrue(adapter["execution"]["dry_run_only"])
        self.assertEqual(adapter["enabled_capabilities"], ["offline_fixture_analysis"])
        self.assertIn("credential_access", adapter["disabled_capabilities"])
        self.assertIn("repository_write", adapter["disabled_capabilities"])
        self.assertIn("pipeline_dispatch", adapter["disabled_capabilities"])


if __name__ == "__main__":
    unittest.main()
