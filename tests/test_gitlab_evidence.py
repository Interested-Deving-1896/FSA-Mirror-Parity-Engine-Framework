import json
import unittest
from jsonschema import Draft202012Validator
from pathlib import Path
from fsa_mpef.gitlab_evidence import redact, to_observations, validate_evidence

ROOT = Path(__file__).parent
def fixture(name):
    return json.loads((ROOT / "fixtures" / name).read_text(encoding="utf-8"))

class GitLabEvidenceTests(unittest.TestCase):
    def test_schema_accepts_complete_and_partial_fixtures(self):
        schema = json.loads((ROOT.parent / "schemas" / "gitlab-evidence-envelope.schema.json").read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        self.assertEqual(list(validator.iter_errors(fixture("gitlab-evidence-complete.json"))), [])
        self.assertEqual(list(validator.iter_errors(fixture("gitlab-evidence-partial.json"))), [])

    def test_schema_rejects_complete_capture_with_more_pages(self):
        schema = json.loads((ROOT.parent / "schemas" / "gitlab-evidence-envelope.schema.json").read_text(encoding="utf-8"))
        evidence = fixture("gitlab-evidence-complete.json")
        evidence["pagination"]["has_more"] = True
        self.assertTrue(list(Draft202012Validator(schema).iter_errors(evidence)))
    def test_complete_fixture_normalizes_with_provenance(self):
        evidence = fixture("gitlab-evidence-complete.json")
        self.assertEqual(validate_evidence(evidence), [])
        obs = to_observations(evidence)["observations"][0]
        self.assertEqual(obs["provider_id"], "gitlab")
        self.assertEqual(obs["identity"]["namespace"], "openos-project")
        self.assertEqual(obs["source_commit"], "d971d675635b4ecea1bc2d84722bbe9161cb3d75")
        self.assertEqual(obs["evidence"]["capture_id"], evidence["capture_id"])

    def test_partial_capture_is_not_promoted(self):
        evidence = fixture("gitlab-evidence-partial.json")
        self.assertEqual(validate_evidence(evidence), [])
        with self.assertRaisesRegex(ValueError, "incomplete"): to_observations(evidence)

    def test_complete_capture_rejects_unfinished_pagination(self):
        evidence = fixture("gitlab-evidence-complete.json")
        evidence["pagination"]["has_more"] = True
        self.assertIn("complete_capture_cannot_have_more_pages", validate_evidence(evidence))

    def test_complete_capture_rejects_collection_errors(self):
        evidence = fixture("gitlab-evidence-complete.json")
        evidence["errors"] = [{"code": "timeout"}]
        self.assertIn("complete_capture_cannot_contain_collection_errors", validate_evidence(evidence))

    def test_commit_id_is_not_used_as_digest(self):
        evidence = fixture("gitlab-evidence-complete.json")
        del evidence["records"][0]["sha256"]
        with self.assertRaisesRegex(ValueError, "sha256"): to_observations(evidence)

    def test_redaction_covers_inline_headers_urls_and_provider_tokens(self):
        value = {
            "headers": {"PRIVATE-TOKEN": "secret-value", "X-Gitlab-Token": "another-secret"},
            "message": "Authorization: Bearer abc.def_123 and PRIVATE-TOKEN=rawsecret",
            "url": "https://user:password@example.test/api?private_token=querysecret&per_page=20",
            "details": ["https://example.test/?job-token=jobsecret", "glpat-abcdefgh12345678"],
        }
        safe = redact(value)
        serialized = json.dumps(safe)
        for secret in ("secret-value", "another-secret", "abc.def_123", "rawsecret",
                       "password", "querysecret", "jobsecret", "glpat-abcdefgh12345678"):
            self.assertNotIn(secret, serialized)
        self.assertIn("per_page=20", safe["url"])
        self.assertEqual(value["headers"]["PRIVATE-TOKEN"], "secret-value")

    def test_redaction_is_recursive_and_non_mutating(self):
        value = {"private_token": "secret", "nested": {"Authorization": "Bearer secret", "ok": 1}}
        safe = redact(value)
        self.assertEqual(safe["private_token"], "[REDACTED]")
        self.assertEqual(safe["nested"]["Authorization"], "[REDACTED]")
        self.assertEqual(safe["nested"]["ok"], 1)
        self.assertEqual(value["private_token"], "secret")

if __name__ == "__main__":
    unittest.main()
