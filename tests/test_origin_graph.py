import json
import unittest
from pathlib import Path
import jsonschema
from fsa_mpef.origin_graph import analyze_origin_graph

ROOT = Path(__file__).parent
SCHEMA = json.loads((ROOT.parent / "schemas" / "origin-graph-evidence.schema.json").read_text(encoding="utf-8"))


def edge(sp, sc, tp, tc, origin="origin-1"):
    return {"source_provider_id": sp, "source_commit": sc, "target_provider_id": tp,
            "target_commit": tc, "origin_id": origin}


class OriginGraphTests(unittest.TestCase):
    def test_clean_chain_is_clear_and_read_only(self):
        report = analyze_origin_graph({"evidence_id": "clean", "edges": [
            edge("gitlab-a", "a1", "github", "b1"),
            edge("github", "b1", "gitlab-b", "c1", "origin-2")]})
        self.assertEqual(report["status"], "clear")
        self.assertFalse(report["provider_accessed"])
        self.assertFalse(report["mutations_performed"])
        self.assertFalse(report["canonical_source_selected"])
        self.assertFalse(report["automatic_repair_allowed"])

    def test_duplicate_edge_is_echo(self):
        item = edge("gitlab-a", "a1", "github", "b1")
        report = analyze_origin_graph({"edges": [item, dict(item)]})
        self.assertEqual(report["status"], "echo_detected")
        self.assertEqual(report["echo_edges"][0]["occurrences"], 2)

    def test_cycle_is_detected(self):
        report = analyze_origin_graph({"edges": [
            edge("gitlab-a", "a1", "github", "b1"),
            edge("github", "b1", "gitlab-a", "a1", "origin-2")]})
        self.assertEqual(report["status"], "cycle_detected")
        self.assertTrue(report["cycles"])

    def test_incomplete_evidence_fails_closed(self):
        report = analyze_origin_graph({"edges": [
            edge("gitlab-a", "a1", "github", "b1"),
            {"source_provider_id": "github", "source_commit": "b1"}]})
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(report["valid_edge_count"], 1)
        self.assertTrue(report["findings"])

    def test_empty_graph_is_incomplete(self):
        report = analyze_origin_graph({"edges": []})
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(report["edge_count"], 0)

    def test_fixtures_validate_against_schema(self):
        for name in ("origin-graph-clean.json", "origin-graph-echo.json", "origin-graph-cycle.json", "origin-graph-incomplete.json"):
            with self.subTest(fixture=name):
                fixture = json.loads((ROOT / "fixtures" / name).read_text(encoding="utf-8"))
                jsonschema.validate(fixture, SCHEMA)

    def test_non_array_edges_rejected(self):
        with self.assertRaises(ValueError):
            analyze_origin_graph({"edges": {}})

    def test_non_object_evidence_rejected(self):
        with self.assertRaises(TypeError):
            analyze_origin_graph([])


if __name__ == "__main__":
    unittest.main()
