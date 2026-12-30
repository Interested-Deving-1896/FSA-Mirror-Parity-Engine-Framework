"""Offline admission validation and dry-run planning for a future GitLab collector.

This module deliberately has no HTTP client, credential loader, or execution path.
"""
from __future__ import annotations

from typing import Any
import re

_ALLOWED_RESOURCES = {"projects", "repository_branches", "repository_tags", "repository_commits"}
_REQUIRED_BOUNDS = {"max_pages", "per_page", "timeout_seconds", "max_response_bytes", "max_retries"}
_HOST_LABEL = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
_PROJECT_SEGMENT = re.compile(r"^[A-Za-z0-9_.-]+$")


def _valid_host(host: Any) -> bool:
    """Accept DNS hostnames only; reject schemes, paths, ports, and URL fragments."""
    return isinstance(host, str) and len(host) <= 253 and "." in host and all(
        _HOST_LABEL.fullmatch(label) is not None for label in host.split(".")
    )


def _valid_project_path(path: Any) -> bool:
    """Accept namespace/project slugs, not URL/path traversal syntax."""
    if not isinstance(path, str) or not path or path != path.strip():
        return False
    segments = path.split("/")
    return len(segments) >= 2 and all(
        segment not in {".", ".."} and _PROJECT_SEGMENT.fullmatch(segment) is not None
        for segment in segments
    )


def validate_collector_policy(policy: dict[str, Any]) -> list[str]:
    """Return policy errors. Live execution and authorization must remain false."""
    if not isinstance(policy, dict):
        return ["policy_must_be_object"]
    errors: list[str] = []
    if policy.get("schema_version") != "1.0":
        errors.append("unsupported_schema_version")
    if policy.get("provider_id") != "gitlab":
        errors.append("provider_id_must_be_gitlab")
    hosts = policy.get("allowed_hosts")
    if not isinstance(hosts, list) or not hosts or any(not _valid_host(h) for h in hosts):
        errors.append("allowed_hosts_must_be_nonempty_strings")
    projects = policy.get("project_allowlist")
    if not isinstance(projects, list) or not projects or any(not _valid_project_path(p) for p in projects):
        errors.append("project_allowlist_must_be_namespace_project_paths")
    resources = policy.get("resources")
    if not isinstance(resources, list) or not resources or any(not isinstance(r, str) or r not in _ALLOWED_RESOURCES for r in resources):
        errors.append("resources_must_be_allowlisted")
    bounds = policy.get("bounds")
    if not isinstance(bounds, dict):
        errors.append("bounds_required")
    else:
        missing = _REQUIRED_BOUNDS - set(bounds)
        if missing:
            errors.append("missing_bounds:" + ",".join(sorted(missing)))
        limits = {"max_pages": (1, 5), "per_page": (1, 100), "timeout_seconds": (1, 30),
                  "max_response_bytes": (1024, 1048576), "max_retries": (0, 2)}
        for key, (minimum, maximum) in limits.items():
            value = bounds.get(key)
            if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
                errors.append(f"bound_{key}_out_of_range")
    if policy.get("execution_enabled") is not False:
        errors.append("execution_must_remain_disabled")
    if policy.get("authorization_granted") is not False:
        errors.append("authorization_must_not_be_inferred")
    if policy.get("redirects_allowed") is not False:
        errors.append("redirects_must_be_disabled")
    return errors


def build_collection_plan(policy: dict[str, Any]) -> dict[str, Any]:
    """Build inert request intents; never performs network or credential operations."""
    errors = validate_collector_policy(policy)
    if errors:
        raise ValueError("invalid collector policy: " + ", ".join(errors))
    intents = [
        {"method": "GET", "host": host, "project_path": project, "resource": resource}
        for host in sorted(set(policy["allowed_hosts"]))
        for project in sorted(set(policy["project_allowlist"]))
        for resource in sorted(set(policy["resources"]))
    ]
    return {
        "schema_version": "1.0",
        "provider_id": "gitlab",
        "mode": "offline_collection_plan",
        "execution_enabled": False,
        "authorization_granted": False,
        "provider_accessed": False,
        "credentials_loaded": False,
        "mutations_performed": False,
        "redirects_allowed": False,
        "bounds": dict(policy["bounds"]),
        "request_intents": intents,
        "request_intent_count": len(intents),
        "approval_required": True,
    }
