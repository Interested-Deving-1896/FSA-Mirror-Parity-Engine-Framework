# Offline origin-chain and echo-loop analysis

The `fsa_mpef.origin_graph.analyze_origin_graph` function consumes captured edge evidence only. Each edge records a source provider/commit, target provider/commit, and origin identifier.

## Findings

- `clear`: no duplicate directed edges, cycles, or malformed records were observed in the supplied evidence. An empty graph is structurally clear but proves nothing; callers must check `edge_count`.
- `echo_detected`: the same directed provider/commit edge occurs more than once.
- `cycle_detected`: a directed cycle exists in the captured lineage graph.
- `incomplete`: one or more records lack required lineage fields. This status takes precedence and fails closed.

Graph nodes use provider ID plus commit identifier. Commit identifiers are provenance labels, not content digests or authority grants. The analyzer does not infer ancestry from timestamps, names, or matching content hashes.

## Safety boundary

The analyzer performs no HTTP/API calls, credential loading, provider access, mirror propagation, conflict resolution, canonical-source selection, or repair. It emits evidence findings only. A `clear` result is limited to submitted records and is not proof that the full provider graph was collected. Collection completeness and freshness remain separate evidence obligations.

## FSA interoperability

This is an MPEF-side evidence analyzer, not a replacement for FSA origin-chain or echo-loop engines. When FSA supplies normalized lineage evidence, an adapter can map it into this envelope. Cross-engine integration must preserve source provenance and must not elevate an observation into authorization.
