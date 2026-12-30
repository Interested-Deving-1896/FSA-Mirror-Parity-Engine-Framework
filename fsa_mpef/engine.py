"""Deterministic offline parity analysis. No provider access or mutations."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from typing import Any


def canonical_identity(observation: dict[str, Any]) -> tuple[str, str, str, str]:
    """Return the provider-independent identity tuple for a repository object."""
    identity = observation.get("identity", {})
    return (
        str(identity.get("host", "")).lower(),
        str(identity.get("namespace", "")).lower(),
        str(identity.get("repository", "")).lower(),
        str(identity.get("ref", "")),
    )


def _valid_digest(value: Any) -> bool:
    if not isinstance(value, str) or len(value) != 64:
        return False
    try:
        int(value, 16)
    except ValueError:
        return False
    return True


def analyze(snapshot: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    """Compare captured observations and report conflicts without choosing a winner."""
    observations = snapshot.get("observations", [])
    required = policy.get("required_fields", ["provider_id", "identity", "digest", "authority"])
    groups: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    findings: list[dict[str, Any]] = []

    for index, item in enumerate(observations):
        missing = [field for field in required if field not in item or item[field] in (None, "", {})]
        digest = item.get("digest")
        if not _valid_digest(digest):
            missing.append("digest:sha256")
        identity = canonical_identity(item)
        if not all(identity):
            missing.append("identity:host,namespace,repository,ref")
        if missing:
            findings.append({
                "observation_index": index,
                "status": "incomplete",
                "missing": sorted(set(missing)),
            })
            continue
        groups[identity].append(item)

    results: list[dict[str, Any]] = []
    for identity, items in sorted(groups.items()):
        digests = sorted({item["digest"].lower() for item in items})
        authorities = sorted({str(item.get("authority", "")) for item in items})
        providers = sorted({str(item.get("provider_id", "")) for item in items})
        if len(digests) > 1:
            status = "divergent"
            reason = "digest_mismatch"
        elif len(authorities) != 1 or authorities[0] not in policy.get("allowed_authorities", []):
            status = "needs_review"
            reason = "authority_missing_ambiguous_or_unrecognized"
        elif len(providers) < policy.get("minimum_observations", 2):
            status = "incomplete"
            reason = "insufficient_provider_observations"
        else:
            status = "equal"
            reason = "all_observed_digests_match"
        results.append({
            "identity": {
                "host": identity[0],
                "namespace": identity[1],
                "repository": identity[2],
                "ref": identity[3],
            },
            "providers": providers,
            "observation_count": len(items),
            "distinct_provider_count": len(providers),
            "digests": digests,
            "declared_authorities": authorities,
            "status": status,
            "reason": reason,
            "mutation_allowed": False,
        })

    overall = "equal"
    statuses = {item["status"] for item in results} | {item["status"] for item in findings}
    if "divergent" in statuses:
        overall = "divergent"
    elif "needs_review" in statuses:
        overall = "needs_review"
    elif "incomplete" in statuses or not results:
        overall = "incomplete"

    report = {
        "schema_version": "1.0",
        "engine": "fsa-mpef-offline-parity",
        "execution_mode": "offline_snapshot_analysis",
        "execution_enabled": False,
        "provider_accessed": False,
        "mutations_performed": False,
        "snapshot_id": snapshot.get("snapshot_id", "unspecified"),
        "overall_status": overall,
        "observation_count": len(observations),
        "object_count": len(results),
        "findings": findings,
        "objects": results,
        "plan": {
            "status": "blocked" if overall != "equal" else "report_only",
            "actions": [],
            "approval_required": True,
            "automatic_conflict_resolution": False,
        },
    }
    # Stable digest lets downstream systems identify identical report content.
    encoded = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
    report["report_sha256"] = hashlib.sha256(encoded).hexdigest()
    return report
