# FSA Mirror Parity Engine Framework

A provider-neutral framework for observing, comparing, validating, and planning mirror-parity operations across Git platforms.

**Initial provider:** GitLab  
**Adapter source:** [Interested-Deving-1896/fork-sync-all-gitlab](https://github.com/Interested-Deving-1896/fork-sync-all-gitlab)  
**Pinned adapter branch:** `unified/osp-ooc-global-root`  
**Pinned adapter commit:** `a551b7f8d3b1d6a5d01921cbd499aea17a7a0688`  
**Previously reviewed adapter commit:** `d971d675635b4ecea1bc2d84722bbe9161cb3d75`  
**Framework status:** foundational, offline-only implementation

## Scope

FSA-MPEF separates platform-neutral parity logic from provider-specific adapters. The implementation includes:

- versioned observation snapshot, policy, FSA invocation, cross-platform #1011 authorization, and captured GitLab evidence contracts;
- a GitLab adapter registration tied to the audited source repository and branch;
- deterministic offline comparison of repository/ref observations;
- fixture-backed evidence normalization with pagination completeness, provenance, and key-based credential redaction;
- offline branch/tag/release metadata comparison with canonical metadata SHA-256 digests and object-ID provenance separation;
- deterministic offline reconciliation planning that emits human-review recommendations only;
- fail-closed handling of missing authority, incomplete evidence, and conflicting digests;
- read-only CI validation.

The evidence adapter consumes captured JSON only. It does not connect to GitLab, fetch credentials, enumerate live projects, push refs, create mirrors, resolve conflicts automatically, or activate production workflows.

## Architecture

```text
Fork-Sync-All (orchestrator / policy authority)
                  |
                  v
      FSA-MPEF provider-neutral core
       |         |          |
   contracts  parity    review planner
       |
       v
  Git-platform adapter contract
       |
       +-- GitLab (offline evidence contract; no live collector)
       +-- future providers (not enabled)
```

FSA remains responsible for orchestration, authorization, and existing mirror-chain authority. MPEF supplies reusable contracts and parity analysis. The GitLab adapter repository remains the provider-specific implementation source.

## Quick start

Requires Python 3.11+. The runtime uses only the standard library; schema/conformance tests require jsonschema (`python -m pip install 'jsonschema>=4.22,<5'`).

```sh
python3 -m unittest discover -s tests -v
python3 -m fsa_mpef.cli compare \
  --snapshot tests/fixtures/gitlab-parity-example.json \
  --policy config/parity-policy.json
python3 -m fsa_mpef.cli plan \
  --report tests/fixtures/reconciliation-divergent-report.json
```

The commands read local JSON only. The planner emits a report-only review plan with no executable actions and cannot apply changes.

## Key contracts

- [Architecture and trust boundaries](docs/architecture.md)
- [Adapter contract](docs/adapter-contract.md)
- [GitLab evidence envelope](docs/gitlab-evidence-contract.md)
- [GitLab evidence schema](schemas/gitlab-evidence-envelope.schema.json)
- [GitLab collector admission contract (offline dry-run only)](docs/gitlab-collector-admission.md)
- [GitLab collector policy schema](schemas/gitlab-collector-policy.schema.json)
- [Branch/tag/release metadata parity](docs/object-metadata-parity.md)
- [Object metadata evidence schema](schemas/object-metadata-evidence.schema.json)
- [Offline reconciliation planning](docs/reconciliation-planning.md)
- [Reconciliation plan schema](schemas/reconciliation-plan.schema.json)
- [FSA invocation/report contract v1](docs/fsa-invocation-contract.md)
- [FSA invocation schema](schemas/fsa-invocation.schema.json)
- [FSA report envelope schema](schemas/fsa-report-envelope.schema.json)
- [Parity semantics](docs/parity-model.md)
- [Authorization and safety](docs/safety-and-authorization.md)
- [Cross-platform Global Authorization #1011 contract](docs/cross-platform-global-authorization.md)
- [Global authorization decision schema](schemas/global-authorization-decision.schema.json)
- [Roadmap](docs/roadmap.md)
- [GitLab adapter registration](adapters/git-platforms/gitlab/adapter.json)
- [Snapshot schema](schemas/parity-snapshot.schema.json)
- [Policy schema](schemas/parity-policy.schema.json)

## Source pinning

The adapter registration pins an immutable commit SHA as well as the requested branch. A branch is a movable Git ref and is not an immutable content pin. The current pin `a551b7f8d3b1d6a5d01921cbd499aea17a7a0688` was observed as the branch head in the GitHub-hosted adapter repository on 2026-12-30. The previous source audit was performed against `d971d675635b4ecea1bc2d84722bbe9161cb3d75`; the pin refresh does **not** claim that the newer commit has received the same source audit or independent review. Review the source diff and repeat the security audit before considering any live collector or execution. The pin itself does not authorize execution.

## Status vocabulary

- equal: all comparable observations agree.
- divergent: comparable observations disagree.
- incomplete: required observations or evidence are missing.
- needs_review: authority is missing/ambiguous or evidence conflicts.
- blocked: policy or safety preconditions prevent a plan.

No status implies that a real remote mirror has been inspected unless the report contains authenticated, complete provider evidence. The current CLI accepts captured fixtures only.

## Development

Run tests with `python3 -m unittest discover -s tests -v`. Contributions should add fixtures for new behavior, preserve deterministic output, avoid provider credentials, and keep provider writes disabled until separately authorized and reviewed.

## Origin-chain and echo-loop evidence

MPEF includes a fixture-driven offline lineage analyzer in `fsa_mpef/origin_graph.py`. It identifies duplicate directed edges, graph cycles, and incomplete records. It never selects a canonical source or performs repair. See [origin-chain analysis](docs/origin-chain-analysis.md) and the [evidence schema](schemas/origin-graph-evidence.schema.json).
