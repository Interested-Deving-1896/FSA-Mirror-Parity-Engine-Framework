"""Fail-closed admission of captured mirror evidence; performs no provider I/O."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any


def evaluate_evidence(evidence: dict[str, Any], expected: dict[str, str], *, now: datetime | None = None, max_age_seconds: int = 900) -> dict[str, Any]:
    """Return a deterministic, non-executable admission decision."""
    reasons: list[str] = []
    if not isinstance(evidence, dict) or not isinstance(expected, dict):
        return _denied(["invalid_input_type"])
    required = ("provider_id", "host", "project_path", "ref", "head_sha")
    for key in required:
        if not isinstance(expected.get(key), str) or not expected[key].strip():
            reasons.append(f"expected_{key}_missing")
    if isinstance(max_age_seconds, bool) or not isinstance(max_age_seconds, int) or not 1 <= max_age_seconds <= 86400:
        reasons.append("max_age_seconds_out_of_bounds")
    for key in ("schema_version", "provider_id", "host", "project_path", "ref", "observed_head", "observed_at", "collection_status", "pagination", "records", "errors"):
        if key not in evidence:
            reasons.append(f"evidence_{key}_missing")
    for key in ("provider_id", "host", "project_path", "ref"):
        if key in expected and evidence.get(key) != expected.get(key):
            reasons.append(f"{key}_mismatch")
    if evidence.get("schema_version") != "1.0":
        reasons.append("unsupported_schema_version")
    if evidence.get("observed_head") != expected.get("head_sha"):
        reasons.append("observed_head_mismatch")
    if evidence.get("collection_status") != "complete":
        reasons.append("collection_not_complete")
    pagination = evidence.get("pagination")
    if not isinstance(pagination, dict):
        reasons.append("pagination_invalid")
    else:
        pages, limit = pagination.get("pages_fetched"), pagination.get("page_limit")
        if isinstance(pages, bool) or not isinstance(pages, int) or pages < 1:
            reasons.append("pagination_pages_invalid")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            reasons.append("pagination_limit_invalid")
        if pagination.get("has_more") is not False or pagination.get("next_page") is not None:
            reasons.append("pagination_incomplete")
    records = evidence.get("records")
    if not isinstance(records, list) or not records:
        reasons.append("records_missing")
    elif any(not isinstance(r, dict) or r.get("project_path") != expected.get("project_path") or r.get("ref") != expected.get("ref") for r in records):
        reasons.append("record_identity_mismatch")
    elif any(not isinstance(r.get("sha256"), str) or len(r["sha256"]) != 64 or any(c not in "0123456789abcdefABCDEF" for c in r["sha256"]) for r in records):
        reasons.append("record_digest_invalid")
    errors = evidence.get("errors")
    if not isinstance(errors, list) or errors:
        reasons.append("collection_errors_present")
    captured = _parse_time(evidence.get("observed_at"))
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        reasons.append("evaluation_clock_timezone_missing")
    if captured is None:
        reasons.append("observed_at_invalid")
    elif current.tzinfo is not None:
        age = (current.astimezone(timezone.utc) - captured).total_seconds()
        if age < -60:
            reasons.append("evidence_from_future")
        elif isinstance(max_age_seconds, int) and not isinstance(max_age_seconds, bool) and 1 <= max_age_seconds <= 86400 and age > max_age_seconds:
            reasons.append("evidence_stale")
    if reasons:
        return _denied(sorted(set(reasons)))
    return {"decision": "admit", "status": "evidence_admitted_for_offline_analysis_only",
            "reasons": [], "binding": {key: expected[key] for key in required},
            "actions": [], "provider_access": False, "provider_writes": False,
            "mirror_propagation": False, "release_authorization": False}


def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(timezone.utc) if parsed.tzinfo is not None else None


def _denied(reasons: list[str]) -> dict[str, Any]:
    return {"decision": "deny", "status": "evidence_not_admitted", "reasons": reasons,
            "binding": None, "actions": [], "provider_access": False,
            "provider_writes": False, "mirror_propagation": False,
            "release_authorization": False}
