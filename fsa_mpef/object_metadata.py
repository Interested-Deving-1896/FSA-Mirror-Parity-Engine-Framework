"""Deterministic offline parity for branch, tag, and release metadata."""
from __future__ import annotations
import hashlib, json
from collections import defaultdict
from typing import Any
SUPPORTED_TYPES = {"branch", "tag", "release"}
def _canonical_digest(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
def analyze_object_metadata(evidence: dict[str, Any], minimum_providers: int = 2) -> dict[str, Any]:
    """Compare captured metadata; object IDs are provenance, never content digests."""
    if not isinstance(evidence, dict): raise TypeError("evidence must be an object")
    records = evidence.get("records", [])
    if not isinstance(records, list): raise ValueError("records must be an array")
    if not isinstance(minimum_providers, int) or minimum_providers < 1: raise ValueError("minimum_providers must be a positive integer")
    groups = defaultdict(list); findings = []
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            findings.append({"record_index": index, "status": "incomplete", "missing": ["record_object"]}); continue
        required = ("provider_id", "host", "namespace", "repository", "object_type", "name", "metadata")
        missing = [key for key in required if key not in record or record[key] in (None, "", {})]
        if record.get("object_type") not in SUPPORTED_TYPES: missing.append("object_type:branch|tag|release")
        if not isinstance(record.get("metadata"), dict): missing.append("metadata:object")
        if missing:
            findings.append({"record_index": index, "status": "incomplete", "missing": sorted(set(missing))}); continue
        identity = tuple(str(record[key]).lower() if key in ("host", "namespace", "repository", "object_type") else str(record[key]) for key in ("host", "namespace", "repository", "object_type", "name"))
        groups[identity].append(record)
    objects = []
    for identity, items in sorted(groups.items()):
        providers = sorted({str(item["provider_id"]) for item in items})
        digests = sorted({_canonical_digest(item["metadata"]) for item in items})
        if len(digests) > 1: status, reason = "divergent", "metadata_digest_mismatch"
        elif len(providers) < minimum_providers: status, reason = "incomplete", "insufficient_distinct_providers"
        else: status, reason = "equal", "canonical_metadata_matches"
        objects.append({"identity": {"host": identity[0], "namespace": identity[1], "repository": identity[2], "object_type": identity[3], "name": identity[4]}, "providers": providers, "distinct_provider_count": len(providers), "observation_count": len(items), "metadata_sha256": digests, "object_ids": sorted({str(item["object_id"]) for item in items if item.get("object_id")}), "status": status, "reason": reason})
    statuses = {item["status"] for item in objects} | {item["status"] for item in findings}
    overall = "divergent" if "divergent" in statuses else "incomplete" if "incomplete" in statuses or not objects else "equal"
    report = {"schema_version": "1.0", "analysis": "offline_object_metadata_parity", "evidence_id": evidence.get("evidence_id", "unspecified"), "overall_status": overall, "record_count": len(records), "object_count": len(objects), "findings": findings, "objects": objects, "execution_enabled": False, "provider_accessed": False, "mutations_performed": False, "plan": {"status": "report_only" if overall == "equal" else "blocked", "actions": [], "approval_required": True, "automatic_conflict_resolution": False}}
    report["report_sha256"] = _canonical_digest(report)
    return report
