import unittest
from datetime import datetime, timezone, timedelta
from fsa_mpef.report_gate import evaluate_evidence

NOW = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)
EXPECTED = {"provider_id": "gitlab", "host": "gitlab.example.invalid", "project_path": "group/project", "ref": "main", "head_sha": "a" * 40}

def fixture():
    return {"schema_version": "1.0", **{k: EXPECTED[k] for k in ("provider_id", "host", "project_path", "ref")},
            "observed_head": EXPECTED["head_sha"], "observed_at": (NOW - timedelta(seconds=30)).isoformat(),
            "collection_status": "complete",
            "pagination": {"pages_fetched": 1, "page_limit": 5, "has_more": False, "next_page": None},
            "records": [{"project_path": EXPECTED["project_path"], "ref": EXPECTED["ref"], "sha256": "b" * 64}], "errors": []}

class EvidenceAdmissionTests(unittest.TestCase):
    def test_exact_fresh_complete_evidence_is_admitted_offline_only(self):
        result = evaluate_evidence(fixture(), EXPECTED, now=NOW)
        self.assertEqual(result["decision"], "admit")
        self.assertEqual(result["binding"], EXPECTED)
        for flag in ("provider_access", "provider_writes", "mirror_propagation", "release_authorization"):
            self.assertFalse(result[flag])
        self.assertEqual(result["actions"], [])

    def test_missing_evidence_is_denied(self):
        self.assertEqual(evaluate_evidence({}, EXPECTED, now=NOW)["decision"], "deny")

    def test_provider_project_ref_and_head_are_exactly_bound(self):
        for field, value in (("provider_id", "github"), ("project_path", "other/project"), ("ref", "release"), ("observed_head", "c" * 40)):
            with self.subTest(field=field):
                evidence = fixture()
                evidence[field] = value
                self.assertEqual(evaluate_evidence(evidence, EXPECTED, now=NOW)["decision"], "deny")

    def test_stale_and_future_evidence_are_denied(self):
        evidence = fixture()
        evidence["observed_at"] = (NOW - timedelta(hours=1)).isoformat()
        self.assertIn("evidence_stale", evaluate_evidence(evidence, EXPECTED, now=NOW)["reasons"])
        evidence = fixture()
        evidence["observed_at"] = (NOW + timedelta(minutes=5)).isoformat()
        self.assertIn("evidence_from_future", evaluate_evidence(evidence, EXPECTED, now=NOW)["reasons"])

    def test_partial_collection_is_denied(self):
        evidence = fixture()
        evidence["collection_status"] = "partial"
        self.assertIn("collection_not_complete", evaluate_evidence(evidence, EXPECTED, now=NOW)["reasons"])

    def test_truncated_pagination_and_errors_are_denied(self):
        evidence = fixture()
        evidence["pagination"]["has_more"] = True
        evidence["errors"] = [{"code": "rate_limited"}]
        reasons = evaluate_evidence(evidence, EXPECTED, now=NOW)["reasons"]
        self.assertIn("pagination_incomplete", reasons)
        self.assertIn("collection_errors_present", reasons)

    def test_record_identity_and_digest_are_validated(self):
        evidence = fixture()
        evidence["records"][0]["project_path"] = "other/project"
        self.assertIn("record_identity_mismatch", evaluate_evidence(evidence, EXPECTED, now=NOW)["reasons"])
        evidence = fixture()
        evidence["records"][0]["sha256"] = "bad"
        self.assertIn("record_digest_invalid", evaluate_evidence(evidence, EXPECTED, now=NOW)["reasons"])

    def test_invalid_age_bounds_boolean_and_unknown_schema_are_denied(self):
        self.assertIn("max_age_seconds_out_of_bounds", evaluate_evidence(fixture(), EXPECTED, now=NOW, max_age_seconds=True)["reasons"])
        self.assertIn("max_age_seconds_out_of_bounds", evaluate_evidence(fixture(), EXPECTED, now=NOW, max_age_seconds=86401)["reasons"])
        self.assertIn("max_age_seconds_out_of_bounds", evaluate_evidence(fixture(), EXPECTED, now=NOW, max_age_seconds="bad")["reasons"])
        evidence = fixture()
        evidence["schema_version"] = "99.0"
        self.assertIn("unsupported_schema_version", evaluate_evidence(evidence, EXPECTED, now=NOW)["reasons"])

    def test_naive_timestamp_is_denied(self):
        evidence = fixture()
        evidence["observed_at"] = "2026-12-31T11:59:00"
        self.assertIn("observed_at_invalid", evaluate_evidence(evidence, EXPECTED, now=NOW)["reasons"])

if __name__ == "__main__":
    unittest.main()
