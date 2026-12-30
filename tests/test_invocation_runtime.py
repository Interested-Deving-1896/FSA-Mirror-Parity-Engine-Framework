import json
import unittest
from pathlib import Path

import jsonschema

from fsa_mpef.invocation import invoke

ROOT = Path(__file__).parent
SCHEMAS = ROOT.parent / "schemas"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class InvocationRuntimeTests(unittest.TestCase):
    def test_invocation_builds_schema_valid_correlated_envelope(self):
        request = load_json(ROOT / "fixtures" / "fsa-invocation-v1.json")
        response = invoke(request)
        request_schema = load_json(SCHEMAS / "fsa-invocation.schema.json")
        response_schema = load_json(SCHEMAS / "fsa-report-envelope.schema.json")
        snapshot_schema = load_json(SCHEMAS / "parity-snapshot.schema.json")
        policy_schema = load_json(SCHEMAS / "parity-policy.schema.json")
        resolver = jsonschema.RefResolver.from_schema(
            request_schema,
            store={
                "https://fsa-mpef.invalid/schemas/parity-snapshot.schema.json": snapshot_schema,
                "https://fsa-mpef.invalid/schemas/parity-policy.schema.json": policy_schema,
            },
        )
        jsonschema.validate(request, request_schema, resolver=resolver)
        jsonschema.validate(response, response_schema)

        self.assertEqual(response["request_id"], request["request_id"])
        self.assertEqual(response["producer"], "fsa-mpef")
        self.assertEqual(response["report"]["overall_status"], "equal")
        self.assertEqual(response["report"]["plan"]["actions"], [])
        self.assertTrue(response["report"]["plan"]["approval_required"])
        self.assertEqual(response["report"]["report_sha256"], invoke(request)["report"]["report_sha256"])
        self.assertEqual(set(response["safety"].values()), {False})

    def test_invocation_rejects_any_enabled_authority_flag(self):
        request = load_json(ROOT / "fixtures" / "fsa-invocation-v1.json")
        request["authorization"]["provider_writes"] = True
        with self.assertRaisesRegex(ValueError, "authorization flags"):
            invoke(request)

    def test_invocation_rejects_unknown_operation_and_live_mode(self):
        request = load_json(ROOT / "fixtures" / "fsa-invocation-v1.json")
        request["operation"] = "apply_plan"
        with self.assertRaisesRegex(ValueError, "unsupported operation"):
            invoke(request)
        request["operation"] = "analyze_snapshot"
        request["execution_mode"] = "live_provider_access"
        with self.assertRaisesRegex(ValueError, "unsupported execution mode"):
            invoke(request)

    def test_invocation_rejects_unsafe_policy(self):
        request = load_json(ROOT / "fixtures" / "fsa-invocation-v1.json")
        request["policy"]["automatic_conflict_resolution"] = True
        with self.assertRaisesRegex(ValueError, "automatic_conflict_resolution"):
            invoke(request)


if __name__ == "__main__":
    unittest.main()
