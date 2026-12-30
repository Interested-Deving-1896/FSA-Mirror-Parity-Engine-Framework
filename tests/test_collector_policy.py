import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from fsa_mpef.collector_policy import build_collection_plan, validate_collector_policy

ROOT = Path(__file__).parent


def fixture():
    return json.loads((ROOT / "fixtures" / "gitlab-collector-policy-dry-run.json").read_text(encoding="utf-8"))


class CollectorPolicyTests(unittest.TestCase):
    def test_fixture_matches_schema_and_policy_validator(self):
        policy = fixture()
        schema = json.loads((ROOT.parent / "schemas" / "gitlab-collector-policy.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(list(Draft202012Validator(schema).iter_errors(policy)), [])
        self.assertEqual(validate_collector_policy(policy), [])

    def test_plan_is_inert_and_deterministic(self):
        policy = fixture()
        first = build_collection_plan(policy)
        self.assertEqual(first, build_collection_plan(policy))
        self.assertFalse(first["execution_enabled"])
        self.assertFalse(first["authorization_granted"])
        self.assertFalse(first["provider_accessed"])
        self.assertFalse(first["credentials_loaded"])
        self.assertFalse(first["mutations_performed"])
        self.assertEqual(first["request_intent_count"], 2)
        self.assertTrue(all(item["method"] == "GET" for item in first["request_intents"]))
        self.assertTrue(all(item["host"] == "gitlab.com" for item in first["request_intents"]))

    def test_execution_or_authorization_cannot_be_enabled(self):
        for field in ("execution_enabled", "authorization_granted", "redirects_allowed"):
            policy = fixture()
            policy[field] = True
            self.assertIn(
                "execution_must_remain_disabled" if field == "execution_enabled" else
                "authorization_must_not_be_inferred" if field == "authorization_granted" else
                "redirects_must_be_disabled",
                validate_collector_policy(policy),
            )
            with self.assertRaises(ValueError):
                build_collection_plan(policy)

    def test_unknown_resources_and_unbounded_limits_fail_closed(self):
        policy = fixture()
        policy["resources"] = ["delete_project"]
        policy["bounds"]["max_pages"] = 500
        errors = validate_collector_policy(policy)
        self.assertIn("resources_must_be_allowlisted", errors)
        self.assertIn("bound_max_pages_out_of_range", errors)

    def test_empty_allowlists_fail_closed(self):
        policy = fixture()
        policy["project_allowlist"] = []
        policy["resources"] = []
        errors = validate_collector_policy(policy)
        self.assertIn("project_allowlist_must_be_namespace_project_paths", errors)
        self.assertIn("resources_must_be_allowlisted", errors)

    def test_host_allowlist_rejects_urls_and_malformed_hosts(self):
        policy = fixture()
        policy["allowed_hosts"] = ["https://gitlab.com/api/v4", "gitlab..example"]
        self.assertIn("allowed_hosts_must_be_nonempty_strings", validate_collector_policy(policy))

    def test_project_allowlist_rejects_traversal_and_url_syntax(self):
        for invalid_path in ("group/../project", "../project", "group/project/..", "group//project", "group/project?x=1", "group\\project", " group/project"):
            policy = fixture()
            policy["project_allowlist"] = [invalid_path]
            self.assertIn("project_allowlist_must_be_namespace_project_paths", validate_collector_policy(policy), invalid_path)
            with self.assertRaises(ValueError, msg=invalid_path):
                build_collection_plan(policy)

    def test_project_allowlist_requires_namespace_and_project(self):
        for invalid_path in ("project", "/group/project", "group/project/"):
            policy = fixture()
            policy["project_allowlist"] = [invalid_path]
            self.assertIn("project_allowlist_must_be_namespace_project_paths", validate_collector_policy(policy))

    def test_boolean_values_are_not_accepted_as_integer_bounds(self):
        for field in ("max_pages", "per_page", "timeout_seconds", "max_response_bytes", "max_retries"):
            policy = fixture()
            policy["bounds"][field] = True
            self.assertIn(f"bound_{field}_out_of_range", validate_collector_policy(policy))


if __name__ == "__main__":
    unittest.main()
