import copy
import json
import unittest
from pathlib import Path

import jsonschema

from fsa_mpef.reconciliation import create_reconciliation_plan

ROOT = Path(__file__).parent
SCHEMA = json.loads((ROOT.parent / "schemas" / "reconciliation-plan.schema.json").read_text(encoding="utf-8"))


def parity_report(status="divergent"):
    return {
        "schema_version": "1.0",
        "engine": "fsa-mpef-offline-parity",
        "snapshot_id": "snapshot-1",
        "overall_status": status,
        "provider_accessed": False,
        "mutations_performed": False,
        "execution_enabled": False,
        "objects": [{
            "identity": {"host": "git.example", "namespace": "team", "repository": "project", "ref": "main"},
            "providers": ["github", "gitlab"],
            "status": status,
            "reason": "digest_mismatch" if status == "divergent" else "all_observed_digests_match",
        }],
        "findings": [],
        "plan": {"actions": [], "automatic_conflict_resolution": False},
    }


class ReconciliationTests(unittest.TestCase):
    def test_divergence_becomes_human_review_not_an_action(self):
        plan = create_reconciliation_plan([parity_report()])
        self.assertEqual(plan["status"], "review_required")
        self.assertEqual(plan["recommendation_count"], 1)
        self.assertEqual(plan["recommendations"][0]["recommendation"], "human_review_required")
        self.assertIsNone(plan["recommendations"][0]["selected_provider"])
        self.assertEqual(plan["actions"], [])
        self.assertFalse(plan["apply_capable"])
        self.assertFalse(plan["provider_accessed"])
        self.assertFalse(plan["mutations_performed"])

    def test_equal_report_produces_no_discrepancies_without_actions(self):
        plan = create_reconciliation_plan([parity_report("equal")])
        self.assertEqual(plan["status"], "no_discrepancies_observed")
        self.assertEqual(plan["recommendation_count"], 0)
        self.assertEqual(plan["actions"], [])

    def test_origin_graph_issue_is_a_review_recommendation(self):
        report = {
            "analysis": "offline_origin_chain_echo",
            "evidence_id": "lineage-1",
            "status": "cycle_detected",
            "provider_accessed": False,
            "mutations_performed": False,
            "canonical_source_selected": False,
            "automatic_repair_allowed": False,
            "cycles": [{"path": ["a@1", "b@2", "a@1"]}],
            "findings": [],
            "echo_edges": [],
        }
        plan = create_reconciliation_plan([report])
        self.assertEqual(plan["recommendations"][0]["status"], "cycle_detected")
        self.assertEqual(plan["recommendations"][0]["recommendation"], "human_review_required")

    def test_incomplete_findings_are_preserved(self):
        report = {
            "analysis": "offline_metadata",
            "evidence_id": "evidence-1",
            "overall_status": "incomplete",
            "provider_accessed": False,
            "mutations_performed": False,
            "objects": [],
            "findings": [{"status": "incomplete", "missing": ["metadata"]}],
        }
        plan = create_reconciliation_plan([report])
        self.assertEqual(plan["recommendations"][0]["status"], "incomplete")

    def test_plan_is_deterministic_and_schema_valid(self):
        report = parity_report()
        first = create_reconciliation_plan([report])
        second = create_reconciliation_plan([copy.deepcopy(report)])
        self.assertEqual(first, second)
        jsonschema.validate(first, SCHEMA)

    def test_unsafe_source_reports_are_rejected(self):
        for key, value in (
            ("provider_accessed", True),
            ("mutations_performed", True),
            ("execution_enabled", True),
            ("canonical_source_selected", True),
        ):
            report = parity_report()
            report[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                create_reconciliation_plan([report])

    def test_embedded_actions_and_automatic_resolution_are_rejected(self):
        report = parity_report()
        report["plan"]["actions"] = [{"operation": "write_ref"}]
        with self.assertRaises(ValueError):
            create_reconciliation_plan([report])
        report = parity_report()
        report["plan"]["automatic_conflict_resolution"] = True
        with self.assertRaises(ValueError):
            create_reconciliation_plan([report])

    def test_empty_and_malformed_inputs_rejected(self):
        with self.assertRaises(ValueError):
            create_reconciliation_plan([])
        with self.assertRaises(TypeError):
            create_reconciliation_plan({})
        with self.assertRaises(ValueError):
            create_reconciliation_plan([{"status": "unknown"}])


if __name__ == "__main__":
    unittest.main()
