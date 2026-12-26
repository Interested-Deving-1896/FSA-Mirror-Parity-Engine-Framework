import json
import unittest
from pathlib import Path

from fsa_mpef.engine import analyze

ROOT = Path(__file__).parent.parent


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.policy = load("config/parity-policy.json")

    def test_equal_fixture_is_report_only(self):
        report = analyze(load("tests/fixtures/gitlab-parity-example.json"), self.policy)
        self.assertEqual(report["overall_status"], "equal")
        self.assertFalse(report["execution_enabled"])
        self.assertFalse(report["provider_accessed"])
        self.assertFalse(report["mutations_performed"])
        self.assertEqual(report["plan"]["actions"], [])

    def test_divergent_fixture_never_selects_winner(self):
        report = analyze(load("tests/fixtures/gitlab-parity-divergent.json"), self.policy)
        self.assertEqual(report["overall_status"], "divergent")
        self.assertEqual(report["objects"][0]["status"], "divergent")
        self.assertFalse(report["objects"][0]["mutation_allowed"])
        self.assertEqual(report["plan"]["status"], "blocked")

    def test_missing_authority_needs_review(self):
        snapshot = {
            "observations": [
                {"provider_id":"one","identity":{"host":"gitlab.com","namespace":"g","repository":"r","ref":"main"},"digest":"a"*64,"authority":"fsa_canonical"},
                {"provider_id":"two","identity":{"host":"gitlab.com","namespace":"g","repository":"r","ref":"main"},"digest":"a"*64,"authority":"unknown"}
            ]
        }
        report = analyze(snapshot, self.policy)
        self.assertEqual(report["overall_status"], "needs_review")

    def test_duplicate_observations_from_one_provider_do_not_satisfy_quorum(self):
        observation = {
            "provider_id": "same-provider",
            "identity": {"host": "gitlab.com", "namespace": "g", "repository": "r", "ref": "main"},
            "digest": "a" * 64,
            "authority": "fsa_canonical"
        }
        report = analyze({"observations": [observation, dict(observation)]}, self.policy)
        self.assertEqual(report["overall_status"], "incomplete")
        self.assertEqual(report["objects"][0]["status"], "incomplete")
        self.assertEqual(report["objects"][0]["reason"], "insufficient_provider_observations")
        self.assertEqual(report["objects"][0]["observation_count"], 2)
        self.assertEqual(report["objects"][0]["distinct_provider_count"], 1)

    def test_distinct_providers_satisfy_quorum(self):
        observation = {
            "provider_id": "provider-one",
            "identity": {"host": "gitlab.com", "namespace": "g", "repository": "r", "ref": "main"},
            "digest": "a" * 64,
            "authority": "fsa_canonical"
        }
        second = dict(observation, provider_id="provider-two")
        report = analyze({"observations": [observation, second]}, self.policy)
        self.assertEqual(report["overall_status"], "equal")
        self.assertEqual(report["objects"][0]["distinct_provider_count"], 2)

    def test_incomplete_observation_is_reported(self):
        report = analyze({"observations":[{"provider_id":"gitlab"}]}, self.policy)
        self.assertEqual(report["overall_status"], "incomplete")
        self.assertTrue(report["findings"])

    def test_report_digest_is_deterministic(self):
        snapshot = load("tests/fixtures/gitlab-parity-example.json")
        first = analyze(snapshot, self.policy)
        second = analyze(snapshot, self.policy)
        self.assertEqual(first["report_sha256"], second["report_sha256"])


if __name__ == "__main__":
    unittest.main()
