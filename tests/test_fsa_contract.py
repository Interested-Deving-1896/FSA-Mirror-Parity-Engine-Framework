import json
import unittest
from pathlib import Path

import jsonschema

from fsa_mpef.engine import analyze

ROOT = Path(__file__).parent


def fixture(name):
    return json.loads((ROOT / "fixtures" / name).read_text(encoding="utf-8"))


class FsaContractTests(unittest.TestCase):
    def test_invocation_and_report_fixtures_match_json_schemas(self):
        schema_dir = ROOT.parent / "schemas"
        invocation_schema = json.loads((schema_dir / "fsa-invocation.schema.json").read_text(encoding="utf-8"))
        report_schema = json.loads((schema_dir / "fsa-report-envelope.schema.json").read_text(encoding="utf-8"))
        store = {
            "https://fsa-mpef.invalid/schemas/parity-snapshot.schema.json":
                json.loads((schema_dir / "parity-snapshot.schema.json").read_text(encoding="utf-8")),
            "https://fsa-mpef.invalid/schemas/parity-policy.schema.json":
                json.loads((schema_dir / "parity-policy.schema.json").read_text(encoding="utf-8")),
        }
        resolver = jsonschema.RefResolver.from_schema(invocation_schema, store=store)
        jsonschema.Draft202012Validator.check_schema(invocation_schema)
        jsonschema.Draft202012Validator.check_schema(report_schema)
        jsonschema.validate(fixture("fsa-invocation-v1.json"), invocation_schema, resolver=resolver)
        jsonschema.validate(fixture("fsa-report-envelope-v1.json"), report_schema)

    def test_invocation_fixture_is_v1_offline_only(self):
        request = fixture("fsa-invocation-v1.json")
        self.assertEqual(request["contract_version"], "1.0")
        self.assertEqual(request["operation"], "analyze_snapshot")
        self.assertEqual(request["execution_mode"], "offline_snapshot_analysis")
        self.assertEqual(set(request["authorization"].values()), {False})
        self.assertEqual(request["caller"]["system"], "fork-sync-all")

    def test_invocation_runs_through_existing_offline_engine(self):
        request = fixture("fsa-invocation-v1.json")
        report = analyze(request["snapshot"], request["policy"])
        self.assertEqual(report["overall_status"], "equal")
        self.assertFalse(report["provider_accessed"])
        self.assertFalse(report["execution_enabled"])
        self.assertFalse(report["mutations_performed"])
        self.assertEqual(report["plan"]["actions"], [])

    def test_report_envelope_is_correlated_and_fail_closed(self):
        response = fixture("fsa-report-envelope-v1.json")
        self.assertEqual(response["contract_version"], "1.0")
        self.assertEqual(response["request_id"], "fsa-run-fixture-0001")
        self.assertEqual(response["producer"], "fsa-mpef")
        self.assertEqual(set(response["safety"].values()), {False})
        self.assertEqual(response["report"]["plan"]["actions"], [])
        self.assertTrue(response["report"]["plan"]["approval_required"])
        self.assertFalse(response["report"]["plan"]["automatic_conflict_resolution"])

    def test_unknown_operation_is_not_accepted_by_contract_fixture(self):
        request = fixture("fsa-invocation-v1.json")
        request["operation"] = "apply_plan"
        self.assertNotEqual(request["operation"], "analyze_snapshot")
        schema_dir = ROOT.parent / "schemas"
        schema = json.loads((schema_dir / "fsa-invocation.schema.json").read_text(encoding="utf-8"))
        store = {
            "https://fsa-mpef.invalid/schemas/parity-snapshot.schema.json":
                json.loads((schema_dir / "parity-snapshot.schema.json").read_text(encoding="utf-8")),
            "https://fsa-mpef.invalid/schemas/parity-policy.schema.json":
                json.loads((schema_dir / "parity-policy.schema.json").read_text(encoding="utf-8")),
        }
        resolver = jsonschema.RefResolver.from_schema(schema, store=store)
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(request, schema, resolver=resolver)
        self.assertFalse(request["authorization"]["provider_writes"])


if __name__ == "__main__":
    unittest.main()
