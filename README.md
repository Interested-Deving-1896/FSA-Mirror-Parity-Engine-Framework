# FSA Mirror Parity Engine Framework

A provider-neutral framework for observing, comparing, validating, and planning mirror-parity operations across Git platforms.

**Initial provider:** GitLab  
**Adapter source:** [Interested-Deving-1896/fork-sync-all-gitlab](https://github.com/Interested-Deving-1896/fork-sync-all-gitlab)  
**Pinned adapter branch:** `unified/osp-ooc-global-root`  
**Framework status:** foundational, offline-only implementation

## Scope

FSA-MPEF separates platform-neutral parity logic from provider-specific adapters. The first increment establishes:

- a versioned observation snapshot contract;
- a GitLab adapter registration pinned to the requested source repository and branch;
- deterministic, offline comparison of repository/ref observations;
- fail-closed handling of missing authority, incomplete evidence, and conflicting digests;
- machine-readable reports and fixture-backed tests;
- read-only CI validation.

This framework does **not** currently connect to GitLab, fetch credentials, enumerate live projects, push refs, create mirrors, resolve conflicts automatically, or activate production workflows.

## Architecture

```text
Fork-Sync-All (orchestrator / policy authority)
                  |
                  v
      FSA-MPEF provider-neutral core
       |         |          |
   contracts  parity     report/planner
       |
       v
  Git-platform adapter contract
       |
       +-- GitLab (phase 1; pinned source branch)
       +-- future providers (not enabled)
```

FSA remains responsible for orchestration, authorization, and existing mirror-chain authority. MPEF supplies reusable contracts and parity analysis. The GitLab adapter repository remains the provider-specific implementation source.

## Quick start

Requires Python 3.11+. The runtime uses only the standard library; schema/conformance tests require `jsonschema` (`python -m pip install 'jsonschema>=4.22,<5'`).

```sh
python3 -m unittest discover -s tests -v
python3 -m fsa_mpef.cli compare \
  --snapshot tests/fixtures/gitlab-parity-example.json \
  --policy config/parity-policy.json
```

The command reads local JSON only and emits a report. It never contacts a provider or applies a plan.

## Key contracts

- [Architecture and trust boundaries](docs/architecture.md)
- [Adapter contract](docs/adapter-contract.md)
- [FSA invocation/report contract v1](docs/fsa-invocation-contract.md)
- [FSA invocation schema](schemas/fsa-invocation.schema.json)
- [FSA report envelope schema](schemas/fsa-report-envelope.schema.json)
- [Parity semantics](docs/parity-model.md)
- [Authorization and safety](docs/safety-and-authorization.md)
- [Roadmap](docs/roadmap.md)
- [GitLab adapter registration](adapters/git-platforms/gitlab/adapter.json)
- [Snapshot schema](schemas/parity-snapshot.schema.json)
- [Policy schema](schemas/parity-policy.schema.json)

## Source pinning

The GitLab adapter registration names the exact repository and branch requested by the project owner. A branch name is a movable Git ref, not an immutable content pin. Before any live adapter execution is considered, record and verify the source commit SHA and establish an update-review process. This repository deliberately does not infer or fabricate that SHA.

## Status vocabulary

- `equal`: all comparable observations agree.
- `divergent`: comparable observations disagree.
- `incomplete`: required observations or evidence are missing.
- `needs_review`: authority is missing/ambiguous or evidence conflicts.
- `blocked`: policy or safety preconditions prevent a plan.

No status implies that a real remote mirror has been inspected unless the report contains authenticated, complete provider evidence. The current CLI accepts captured fixtures only.

## Development

Run tests with `python3 -m unittest discover -s tests -v`. Contributions should add fixtures for new behavior, preserve deterministic output, avoid provider credentials, and keep provider writes disabled until separately authorized and reviewed.
