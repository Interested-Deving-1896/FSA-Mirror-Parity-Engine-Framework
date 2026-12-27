"""Deterministic, offline, review-only reconciliation planning.

This module converts analyzer reports into human-review recommendations. It
never chooses a provider, constructs executable operations, or applies changes.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

_ALLOWED_STATUSES = {
    "equal", "clear", "divergent", "needs_review", "incomplete",
    "echo_detected", "cycle_detected",
}
_REVIEW_STATUSES = _ALLOWED_STATUSES - {"equal", "clear"}


def _canonical_sha256(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _validate_report(report: Any, index: int) -> tuple[str, str, list[dict[str, Any]]]:
    if not isinstance(report, dict):
        raise ValueError(f"reports[{index}] must be an object")
    if report.get("provider_accessed", False) is not False:
        raise ValueError(f"reports[{index}] indicates provider access")
    if report.get("mutations_performed", False) is not False:
        raise ValueError(f"reports[{index}] indicates mutations")
    if report.get("execution_enabled", False) is not False:
        raise ValueError(f"reports[{index}] indicates enabled execution")
    if report.get("canonical_source_selected", False) is not False:
        raise ValueError(f"reports[{index}] indicates canonical-source selection")
    if report.get("automatic_repair_allowed", False) is not False:
        raise ValueError(f"reports[{index}] indicates automatic repair")
    embedded_plan = report.get("plan")
    if embedded_plan is not None:
        if not isinstance(embedded_plan, dict):
            raise ValueError(f"reports[{index}].plan must be an object")
        if embedded_plan.get("actions", []) != []:
            raise ValueError(f"reports[{index}] contains executable actions")
        if embedded_plan.get("automatic_conflict_resolution", False) is not False:
            raise ValueError(f"reports[{index}] enables automatic conflict resolution")

    report_type = str(report.get("analysis") or report.get("engine") or "unspecified")
    report_id = str(report.get("evidence_id") or report.get("snapshot_id") or f"report-{index}")
    items: list[dict[str, Any]] = []
    objects = report.get("objects", [])
    findings = report.get("findings", [])
    if not isinstance(objects, list) or not isinstance(findings, list):
        raise ValueError(f"reports[{index}] objects and findings must be arrays")

    for object_index, obj in enumerate(objects):
        if not isinstance(obj, dict):
            raise ValueError(f"reports[{index}].objects[{object_index}] must be an object")
        status = obj.get("status")
        if status not in _ALLOWED_STATUSES:
            raise ValueError(f"reports[{index}].objects[{object_index}] has an unsupported status")
        if status in _REVIEW_STATUSES:
            items.append({
                "source_report_index": index,
                "source_report_id": report_id,
                "source_report_type": report_type,
                "source_report_sha256": report.get("report_sha256"),
                "source_item_index": object_index,
                "status": status,
                "reason": str(obj.get("reason") or status),
                "identity": obj.get("identity", {}),
                "providers": sorted({str(p) for p in obj.get("providers", [])}),
                "recommendation": "human_review_required",
                "selected_provider": None,
            })

    for finding_index, finding in enumerate(findings):
        if not isinstance(finding, dict):
            raise ValueError(f"reports[{index}].findings[{finding_index}] must be an object")
        status = finding.get("status")
        if status not in _ALLOWED_STATUSES:
            raise ValueError(f"reports[{index}].findings[{finding_index}] has an unsupported status")
        if status in _REVIEW_STATUSES:
            items.append({
                "source_report_index": index,
                "source_report_id": report_id,
                "source_report_type": report_type,
                "source_report_sha256": report.get("report_sha256"),
                "source_item_index": finding_index,
                "status": status,
                "reason": str(finding.get("reason") or status),
                "identity": finding.get("identity", {}),
                "providers": [],
                "recommendation": "human_review_required",
                "selected_provider": None,
            })

    if not objects and not findings:
        status = report.get("overall_status", report.get("status"))
        if status not in _ALLOWED_STATUSES:
            raise ValueError(f"reports[{index}] has no supported overall status")
        if status in _REVIEW_STATUSES:
            items.append({
                "source_report_index": index,
                "source_report_id": report_id,
                "source_report_type": report_type,
                "source_report_sha256": report.get("report_sha256"),
                "source_item_index": None,
                "status": status,
                "reason": str(report.get("reason") or status),
                "identity": {"evidence_id": report_id},
                "providers": [],
                "recommendation": "human_review_required",
                "selected_provider": None,
            })
    return report_type, report_id, items


def create_reconciliation_plan(reports: list[dict[str, Any]]) -> dict[str, Any]:
    """Create stable review recommendations from already-captured reports."""
    if not isinstance(reports, list):
        raise TypeError("reports must be an array")
    if not reports:
        raise ValueError("at least one analyzer report is required")

    recommendations: list[dict[str, Any]] = []
    sources = []
    for index, report in enumerate(reports):
        report_type, report_id, items = _validate_report(report, index)
        sources.append({
            "report_index": index,
            "report_id": report_id,
            "report_type": report_type,
            "report_sha256": report.get("report_sha256"),
        })
        recommendations.extend(items)

    recommendations.sort(key=lambda item: (
        item["source_report_index"],
        -1 if item["source_item_index"] is None else item["source_item_index"],
        item["status"],
        json.dumps(item["identity"], sort_keys=True, separators=(",", ":")),
    ))
    plan: dict[str, Any] = {
        "schema_version": "1.0",
        "planner": "fsa-mpef-offline-reconciliation",
        "execution_mode": "offline_report_planning",
        "status": "review_required" if recommendations else "no_discrepancies_observed",
        "source_reports": sources,
        "recommendation_count": len(recommendations),
        "recommendations": recommendations,
        "actions": [],
        "approval_required": True,
        "human_review_required": bool(recommendations),
        "automatic_conflict_resolution": False,
        "provider_accessed": False,
        "mutations_performed": False,
        "execution_enabled": False,
        "apply_capable": False,
        "canonical_source_selected": False,
    }
    plan["plan_sha256"] = _canonical_sha256(plan)
    return plan
