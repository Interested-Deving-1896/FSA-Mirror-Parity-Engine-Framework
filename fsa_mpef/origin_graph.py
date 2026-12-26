"""Deterministic offline origin-chain and echo-loop analysis.

Consumes captured lineage records only. No provider access, authority inference,
canonical-source selection, or mutation is performed.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

_REQUIRED = ("source_provider_id", "source_commit", "target_provider_id", "target_commit", "origin_id")


def _node(provider: str, commit: str) -> str:
    return f"{provider}@{commit}"


def analyze_origin_graph(evidence: dict[str, Any]) -> dict[str, Any]:
    """Analyze captured origin edges for missing evidence, echoes, and cycles."""
    if not isinstance(evidence, dict):
        raise TypeError("evidence must be an object")
    edges = evidence.get("edges", [])
    if not isinstance(edges, list):
        raise ValueError("edges must be an array")

    findings = []
    if not edges:
        findings.append({"status": "incomplete", "missing": ["edges:non_empty"]})
    normalized = []
    for index, edge in enumerate(edges):
        if not isinstance(edge, dict):
            findings.append({"edge_index": index, "status": "incomplete", "missing": ["edge:object"]})
            continue
        missing = [key for key in _REQUIRED if not isinstance(edge.get(key), str) or not edge[key].strip()]
        if missing:
            findings.append({"edge_index": index, "status": "incomplete", "missing": missing})
            continue
        normalized.append(tuple(edge[key].strip() for key in _REQUIRED))

    counts = Counter((item[0], item[1], item[2], item[3]) for item in normalized)
    echo_edges = [
        {"source": _node(key[0], key[1]), "target": _node(key[2], key[3]), "occurrences": count}
        for key, count in sorted(counts.items()) if count > 1
    ]

    adjacency = defaultdict(set)
    for sp, sc, tp, tc, _origin in normalized:
        adjacency[_node(sp, sc)].add(_node(tp, tc))

    visited, active, cycles = set(), set(), set()

    def visit(node, path):
        if node in active:
            start = path.index(node)
            ring = (path[start:] + [node])[:-1]
            rotations = [tuple(ring[i:] + ring[:i]) for i in range(len(ring))]
            canonical = min(rotations)
            cycles.add(canonical + (canonical[0],))
            return
        if node in visited:
            return
        visited.add(node)
        active.add(node)
        for child in sorted(adjacency.get(node, set())):
            visit(child, path + [node])
        active.remove(node)

    all_nodes = sorted(set(adjacency) | {child for children in adjacency.values() for child in children})
    for node in all_nodes:
        if node not in visited:
            visit(node, [])

    cycle_findings = [{"path": list(cycle)} for cycle in sorted(cycles)]
    if findings:
        status = "incomplete"
    elif cycle_findings:
        status = "cycle_detected"
    elif echo_edges:
        status = "echo_detected"
    else:
        status = "clear"

    return {
        "schema_version": "1.0",
        "analysis": "offline_origin_chain_echo",
        "evidence_id": evidence.get("evidence_id", "unspecified"),
        "status": status,
        "edge_count": len(edges),
        "valid_edge_count": len(normalized),
        "node_count": len(all_nodes),
        "echo_edges": echo_edges,
        "cycles": cycle_findings,
        "findings": findings,
        "provider_accessed": False,
        "mutations_performed": False,
        "canonical_source_selected": False,
        "automatic_repair_allowed": False,
    }
