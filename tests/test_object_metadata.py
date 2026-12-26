import json, unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from fsa_mpef.object_metadata import analyze_object_metadata
ROOT=Path(__file__).parent
SCHEMA=json.loads((ROOT.parent/"schemas"/"object-metadata-evidence.schema.json").read_text(encoding="utf-8"))
def fixture(name): return json.loads((ROOT/"fixtures"/name).read_text(encoding="utf-8"))
class ObjectMetadataTests(unittest.TestCase):
 def test_fixtures_validate(self):
  validator=Draft202012Validator(SCHEMA)
  for name in ("object-metadata-equal.json","object-metadata-divergent.json","object-metadata-incomplete.json"):
   with self.subTest(name=name): self.assertEqual(list(validator.iter_errors(fixture(name))),[])
 def test_branch_tag_release_parity_and_object_ids_are_provenance(self):
  report=analyze_object_metadata(fixture("object-metadata-equal.json"))
  self.assertEqual(report["overall_status"],"equal")
  self.assertEqual({x["identity"]["object_type"] for x in report["objects"]},{"branch","tag","release"})
  release=next(x for x in report["objects"] if x["identity"]["object_type"]=="release")
  self.assertEqual(release["object_ids"],["release-1","release-2"]); self.assertEqual(len(release["metadata_sha256"]),1)
  self.assertEqual(report["plan"]["actions"],[]); self.assertFalse(report["provider_accessed"]); self.assertFalse(report["mutations_performed"])
 def test_release_metadata_difference_is_divergent(self): self.assertEqual(analyze_object_metadata(fixture("object-metadata-divergent.json"))["overall_status"],"divergent")
 def test_missing_or_unsupported_metadata_fails_closed(self):
  report=analyze_object_metadata(fixture("object-metadata-incomplete.json")); self.assertEqual(report["overall_status"],"incomplete"); self.assertTrue(report["findings"])
 def test_duplicate_provider_does_not_satisfy_quorum(self):
  e=fixture("object-metadata-equal.json"); e["records"]=[e["records"][0],dict(e["records"][0])]
  report=analyze_object_metadata(e); self.assertEqual(report["objects"][0]["distinct_provider_count"],1); self.assertEqual(report["overall_status"],"incomplete")
 def test_empty_evidence_is_incomplete(self): self.assertEqual(analyze_object_metadata({"records":[]})["overall_status"],"incomplete")
 def test_invalid_inputs_rejected(self):
  with self.assertRaises(TypeError): analyze_object_metadata([])
  with self.assertRaises(ValueError): analyze_object_metadata({"records":{}})
  with self.assertRaises(ValueError): analyze_object_metadata({"records":[]},0)
if __name__=="__main__": unittest.main()
