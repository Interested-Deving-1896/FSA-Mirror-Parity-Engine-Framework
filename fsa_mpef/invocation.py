"""Versioned, offline-only FSA invocation boundary."""

from __future__ import annotations

from typing import Any

from .engine import analyze

_REQUIRED_AUTHORIZATION = {
    "provider_access": False,
    "provider_writes": False,
    "mirror_propagation": False,
    "conflict_resolution": False,
}


def invoke(request: dict[str, Any]) -> dict[str, Any]:
    """Analyze an inline snapshot and return a correlated, report-only envelope.

    Callers should validate the complete request against the published JSON
    Schema before invoking this function. Critical authority and dispatch
    invariants are also enforced here so malformed requests fail closed.
    """
    if not isinstance(request, dict):
        raise ValueError("request must be a JSON object")
    if request.get("contract_version") != "1.0":
        raise ValueError("unsupported contract version")
    request_id = request.get("request_id")
    if not isinstance(request_id, str) or not request_id or len(request_id) > 128:
        raise ValueError("request_id must be a non-empty string of at most 128 characters")
    caller = request.get("caller")
    if not isinstance(caller, dict) or caller.get("system") != "fork-sync-all":
        raise ValueError("caller must identify fork-sync-all")
    if not isinstance(caller.get("version"), str) or not caller["version"]:
        raise ValueError("caller.version is required")
    if request.get("operation") != "analyze_snapshot":
        raise ValueError("unsupported operation")
    if request.get("execution_mode") != "offline_snapshot_analysis":
        raise ValueError("unsupported execution mode")
    if request.get("authorization") != _REQUIRED_AUTHORIZATION:
        raise ValueError("all provider and mutation authorization flags must be false")
    snapshot = request.get("snapshot")
    policy = request.get("policy")
    if not isinstance(snapshot, dict) or not isinstance(policy, dict):
        raise ValueError("snapshot and policy must be JSON objects")
    if policy.get("provider_writes_enabled") is not False:
        raise ValueError("policy provider_writes_enabled must be false")
    if policy.get("approval_required") is not True:
        raise ValueError("policy approval_required must be true")
    if policy.get("automatic_conflict_resolution") is not False:
        raise ValueError("policy automatic_conflict_resolution must be false")

    report = analyze(snapshot, policy)
    return {
        "contract_version": "1.0",
        "request_id": request_id,
        "producer": "fsa-mpef",
        "execution_mode": "offline_snapshot_analysis",
        "safety": {
            "provider_accessed": False,
            "mutations_performed": False,
            "execution_enabled": False,
            "automatic_conflict_resolution": False,
        },
        "report": report,
    }
