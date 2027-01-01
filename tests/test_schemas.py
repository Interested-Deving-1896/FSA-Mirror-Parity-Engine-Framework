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
        validator = Draft202012Validator(schema)

        broadened = json.loads(json.dumps(fixture))
        broadened["operation"]["scope"]["direction"] = "unrestricted"
        self.assertTrue(list(validator.iter_errors(broadened)))

        malformed_digest = json.loads(json.dumps(fixture))
        malformed_digest["operation"]["plan_sha256"] = "not-a-digest"
        self.assertTrue(list(validator.iter_errors(malformed_digest)))

        missing_actor = json.loads(json.dumps(fixture))
        del missing_actor["operation"]["actor"]
        self.assertTrue(list(validator.iter_errors(missing_actor)))

        missing_signature_evidence = json.loads(json.dumps(fixture))
        del missing_signature_evidence["evidence"]["signature_ref"]
        self.assertTrue(list(validator.iter_errors(missing_signature_evidence)))

        unexpected_authority_field = json.loads(json.dumps(fixture))
        unexpected_authority_field["operation"]["unbounded_scope"] = True
        self.assertTrue(list(validator.iter_errors(unexpected_authority_field)))

    def test_gitlab_adapter_pin_is_immutable_but_not_misrepresented_as_audit_approval(self):
        adapter = load("adapters/git-platforms/gitlab/adapter.json")
        source = adapter["source"]
        self.assertEqual(source["branch"], "unified/osp-ooc-global-root")
        self.assertEqual(source["immutable_commit"],
                         "a551b7f8d3b1d6a5d01921cbd499aea17a7a0688")
        self.assertEqual(source["previously_reviewed_commit"],
                         "d971d675635b4ecea1bc2d84722bbe9161cb3d75")
        self.assertTrue(adapter["trust"]["source_commit_sha_verified"])
        self.assertFalse(adapter["trust"]["source_commit_sha_audited"])
        self.assertTrue(adapter["trust"]["requires_source_diff_review_before_live_execution"])
        self.assertFalse(adapter["execution"]["enabled"])
        self.assertTrue(adapter["execution"]["read_only"])
        self.assertTrue(adapter["execution"]["dry_run_only"])
        self.assertEqual(adapter["enabled_capabilities"], ["offline_fixture_analysis"])
        self.assertIn("credential_access", adapter["disabled_capabilities"])
        self.assertIn("repository_write", adapter["disabled_capabilities"])
        self.assertIn("pipeline_dispatch", adapter["disabled_capabilities"])

    def test_refreshed_gitlab_source_audit_captures_mutation_paths(self):
        audit = (ROOT / "docs/gitlab-source-audit.md").read_text(encoding="utf-8")
        self.assertIn("uses wildcard branch and tag refspecs with", audit)
        self.assertIn("force-push an upstream branch over a fork branch", audit)
        self.assertIn("GitHub contents PUT and GitLab file POST/PUT", audit)
        self.assertIn("creates and pushes consumer OTA branches", audit)
        self.assertIn("not security-approved", audit)
        self.assertIn("No adapter script, GitHub workflow, GitLab pipeline", audit)


    def test_refreshed_workflow_and_credential_findings_are_recorded(self):
        audit = (ROOT / "docs/gitlab-source-audit.md").read_text(encoding="utf-8")
        self.assertIn("contents: write", audit)
        self.assertIn("higher-precedence pipeline/project/group/instance variables", audit)
        self.assertIn("trusted GitLab origin allowlist", audit)
        self.assertIn("ota-opt-in", audit)



    def test_cross_variant_ci_writer_is_captured_as_blocked(self):
        audit = (ROOT / "docs/gitlab-source-audit.md").read_text(encoding="utf-8")
        self.assertIn("sync-to-github", audit)
        self.assertIn("GH_TOKEN", audit)
        self.assertIn("GitHub default branch through the Contents API", audit)
        self.assertIn('DRY_RUN: "true"', audit)
        self.assertIn("no job, token, pipeline, or provider endpoint was executed", audit)



    def test_mpef_validation_workflows_keep_read_only_permissions_and_record_hardening(self):
        offline = (ROOT / ".github/workflows/mpef-offline-validation.yml").read_text(encoding="utf-8")
        validate = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        audit = (ROOT / "docs/gitlab-source-audit.md").read_text(encoding="utf-8")
        for workflow in (offline, validate):
            self.assertIn("permissions:", workflow)
            self.assertIn("contents: read", workflow)
            self.assertIn("curl --fail --location --retry 3", workflow)
            self.assertIn('Authorization: Bearer ${GH_TOKEN}', workflow)
            self.assertIn('jsonschema>=4.22,<5', workflow)
        self.assertIn("does not itself validate the redirect destination", audit)
        self.assertIn("Dependency reproducibility", audit)
        self.assertIn("No test pass is claimed", audit)



    def test_staged_union_workflow_is_recorded_as_read_only_in_adapter_audit(self):
        audit = (ROOT / "docs/gitlab-source-audit.md").read_text(encoding="utf-8")
        self.assertIn("Additional adapter workflow inventory", audit)
        self.assertIn("contents: read", audit)
        self.assertIn("does not use `pull_request_target`", audit)
        self.assertIn("staged-union contract test only", audit)
        self.assertIn("no explicit job timeout", audit)


    def test_template_propagation_manifest_and_recursive_exclusion_gaps_are_recorded(self):
        script = (ROOT / "scripts/sync-template-gitlab.sh").read_text(encoding="utf-8")
        audit = (ROOT / "docs/gitlab-source-audit.md").read_text(encoding="utf-8")
        self.assertIn('MANIFEST_FILE="${MANIFEST_FILE:-config/template-manifest.yml}"', script)
        self.assertIn('find . -type f', script)
        self.assertIn('case "$path" in', script)
        self.assertIn("The declared manifest is not enforced", audit)
        self.assertIn("Directory exclusions are not recursive", audit)
        self.assertIn("Per-file write failures are not reflected", audit)

    def test_gitlab_api_token_destination_requires_explicit_origin_allowlist(self):
        helper = (ROOT / "scripts/gl-api.sh").read_text(encoding="utf-8")
        audit = (ROOT / "docs/gitlab-source-audit.md").read_text(encoding="utf-8")
        self.assertIn('GITLAB_URL="${GITLAB_URL:-https://gitlab.com}"', helper)
        self.assertIn('"PRIVATE-TOKEN: ${GITLAB_TOKEN}"', helper)
        self.assertIn("explicit HTTPS scheme/host/port allowlist", audit)
        self.assertIn("No template sync, GitLab API request, token use", audit)

if __name__ == "__main__":
    unittest.main()