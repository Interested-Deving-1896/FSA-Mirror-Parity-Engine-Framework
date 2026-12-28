"""Offline validation and normalization for captured GitLab evidence.

No HTTP client and no credential access are provided here.
"""
from __future__ import annotations
from copy import deepcopy
import re
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

_SECRET_KEYS = {
    "authorization", "private_token", "x_gitlab_token", "job_token",
    "deploy_token", "access_token", "refresh_token", "password",
    "client_secret", "client_assertion", "api_key", "api_secret",
    "token", "id_token", "jwt", "session", "set_cookie", "cookie",
}
_SECRET_QUERY_KEYS = _SECRET_KEYS | {"auth", "key", "signature", "sig"}
_TEXT_SECRET_PATTERNS = (
    (re.compile(r"(?i)\\b(Bearer|Basic)\\s+[A-Za-z0-9._~+/=-]+"), r"\\1 [REDACTED]"),
    (re.compile(r"(?i)\\b(PRIVATE-TOKEN|JOB-TOKEN|X-GITLAB-TOKEN|Authorization)\\s*[:=]\\s*([^\\s,;]+)"), r"\\1: [REDACTED]"),
    (re.compile(r"(?i)\\b(?:glpat-|gldt-|glrt-)[A-Za-z0-9_-]{8,}"), "[REDACTED]"),
    (re.compile(r"(?i)\\bgh[pousr]_[A-Za-z0-9_]{20,}"), "[REDACTED]"),
)


def _redact_string(value: str) -> str:
    """Redact common inline credentials and sensitive URL components."""
    for pattern, replacement in _TEXT_SECRET_PATTERNS:
        value = pattern.sub(replacement, value)

    # Sanitize URL query parameters without changing unrelated query values.
    url_pattern = re.compile(r"https?://[^\\s<>\\\"']+", re.IGNORECASE)
    def sanitize_url(match: re.Match[str]) -> str:
        raw = match.group(0)
        suffix = ""
        while raw and raw[-1] in ".,);]":
            suffix = raw[-1] + suffix
            raw = raw[:-1]
        try:
            parts = urlsplit(raw)
            query = [
                (key, "[REDACTED]" if key.lower().replace("-", "_") in _SECRET_QUERY_KEYS else item)
                for key, item in parse_qsl(parts.query, keep_blank_values=True)
            ]
            netloc = parts.netloc
            if "@" in netloc:
                netloc = "[REDACTED]@" + netloc.rsplit("@", 1)[1]
            return urlunsplit((parts.scheme, netloc, parts.path, urlencode(query), parts.fragment)) + suffix
        except ValueError:
            return "[REDACTED_URL]" + suffix
    return url_pattern.sub(sanitize_url, value)


def redact(value: Any) -> Any:
    """Return a deep copy with credential-like keys and inline secrets redacted."""
    if isinstance(value, dict):
        return {
            key: ("[REDACTED]" if str(key).lower().replace("-", "_") in _SECRET_KEYS else redact(item))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        return _redact_string(value)
    return deepcopy(value)

def validate_evidence(envelope: dict[str, Any]) -> list[str]:
    """Return validation errors; incomplete captures are never silently complete."""
    if not isinstance(envelope, dict):
        return ["envelope_must_be_object"]
    errors = []
    if envelope.get("schema_version") != "1.0": errors.append("unsupported_schema_version")
    if envelope.get("provider_id") != "gitlab": errors.append("provider_id_must_be_gitlab")
    if not envelope.get("capture_id"): errors.append("capture_id_required")
    if not envelope.get("captured_at"): errors.append("captured_at_required")
    status = envelope.get("collection_status")
    if status not in {"complete", "partial", "failed"}: errors.append("invalid_collection_status")
    pagination = envelope.get("pagination")
    if not isinstance(pagination, dict):
        errors.append("pagination_required")
    else:
        for field in ("pages_fetched", "page_limit", "has_more"):
            if field not in pagination: errors.append(f"pagination_{field}_required")
        if isinstance(pagination.get("pages_fetched"), int) and pagination["pages_fetched"] < 0: errors.append("pagination_pages_fetched_must_be_nonnegative")
        if isinstance(pagination.get("page_limit"), int) and pagination["page_limit"] < 1: errors.append("pagination_page_limit_must_be_positive")
        if status == "complete" and pagination.get("has_more") is True: errors.append("complete_capture_cannot_have_more_pages")
        if status == "complete" and pagination.get("pages_fetched", 0) == 0: errors.append("complete_capture_requires_a_fetched_page")
    if not isinstance(envelope.get("records"), list): errors.append("records_must_be_array")
    if not isinstance(envelope.get("errors", []), list): errors.append("errors_must_be_array")
    if status == "complete" and envelope.get("errors"): errors.append("complete_capture_cannot_contain_collection_errors")
    return errors

def to_observations(envelope: dict[str, Any]) -> dict[str, Any]:
    """Convert complete captured records; commit IDs are provenance, not digests."""
    errors = validate_evidence(envelope)
    if errors: raise ValueError("invalid GitLab evidence: " + ", ".join(errors))
    if envelope["collection_status"] != "complete":
        raise ValueError("incomplete GitLab evidence cannot become parity observations")
    observations = []
    for index, record in enumerate(envelope["records"]):
        if not isinstance(record, dict): raise ValueError(f"record_{index}_must_be_object")
        if not isinstance(record.get("project_path"), str) or "/" not in record["project_path"].strip("/"):
            raise ValueError(f"record_{index}_project_path_must_include_namespace")
        missing = [field for field in ("project_path", "ref", "sha256") if not record.get(field)]
        if missing: raise ValueError(f"record_{index}_missing_{','.join(missing)}")
        path = record["project_path"]
        observations.append({
            "provider_id": "gitlab",
            "identity": {"host": envelope.get("host", "gitlab.com"), "namespace": path.rsplit("/", 1)[0] if "/" in path else "", "repository": path.rsplit("/", 1)[-1], "ref": record["ref"]},
            "digest": record["sha256"], "digest_algorithm": "sha256",
            "authority": record.get("authority", "external_provider"),
            "origin_id": record.get("origin_id", ""), "source_commit": record.get("commit_id", ""),
            "evidence": {"capture_id": envelope["capture_id"], "captured_at": envelope["captured_at"], "collector_version": envelope.get("collector_version", "unknown"), "record_index": index}
        })
    return {"schema_version": "1.0", "snapshot_id": envelope["capture_id"], "captured_at": envelope["captured_at"], "observations": observations}
