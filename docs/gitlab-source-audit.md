# GitLab adapter source audit

## Identity and immutable provenance

- Repository: `Interested-Deving-1896/fork-sync-all-gitlab`
- Requested branch: `unified/osp-ooc-global-root`
- Current observed branch-head commit (GitHub-hosted repository): `a551b7f8d3b1d6a5d01921cbd499aea17a7a0688`
- Previously reviewed source commit: `d971d675635b4ecea1bc2d84722bbe9161cb3d75`
- Pin observation: GitHub repository branch metadata, 2026-12-30.
- Audit method for the prior review: read-only GitHub repository tree and raw-file inspection at the immutable commit `d971d675635b4ecea1bc2d84722bbe9161cb3d75`. No source workflow or script was executed.
- **Audit status:** the previous source findings below apply to `d971d675635b4ecea1bc2d84722bbe9161cb3d75`. The refreshed pin `a551b7f8d3b1d6a5d01921cbd499aea17a7a0688` is an immutable observed source reference, but its intervening diff has not been independently security-audited. Do not treat the pin refresh as a new source approval.

## Source layout reviewed at the previously reviewed commit

The inspected tree contains:

- `.gitlab-ci.yml` and `.github/workflows/materialize-global-unified-root.yml`;
- `AGENTS.md`, `integration/README-global-unified-root.md`, and `integration/global-unified-root.json`;
- GitLab API helper `scripts/gl-api.sh`;
- four-source materializer `scripts/materialize_global_root.py`;
- fork, mirror-chain, template, OTA delivery/discovery, cross-variant sync, and merge scripts;
- OTA blocklist/registry and template-consumer configuration;
- materializer unit tests.

## Operational findings from the prior source review

1. **The repository is not a read-only adapter.** Its declared purpose includes fork synchronization, mirror-chain management, template propagation, OTA delivery/discovery, and cross-variant synchronization.
2. **GitLab CI can perform writes.** The CI configuration defines scheduled and manually startable jobs for fork sync, mirror-chain pushes, template propagation, OTA delivery/discovery, and GitLab-to-GitHub synchronization. The repository guidance states that its GitLab token needs `api` and `write_repository` scopes.
3. **Cross-variant code can write to both providers.** `scripts/variant-merge.py` contains GitHub PUT and GitLab POST/PUT paths. Its `--dry-run` flag is opt-in, not a default safety boundary. It must not be called by MPEF.
4. **The GitLab API helper is credential-bearing and mutating-capable.** `scripts/gl-api.sh` requires `GITLAB_TOKEN` and wraps arbitrary HTTP methods; it is not suitable as a read-only MPEF client.
5. **The global-root workflow is manually dispatched and write-enabled.** It declares `contents: write` and `pull-requests: write`, materializes four branch trees, then pushes a generated branch and opens a draft PR. It does not update the four source branches, but it is still a provider write workflow and was not dispatched during the prior audit.
6. **Materialization is distinct from reconciliation.** The Python materializer fetches four named GitHub repository branch refs, records resolved commit IDs, preserves each source in its own namespace, records file digests/modes/symlinks/gitlinks/LFS pointers, and emits path/conflict/provenance reports. It does not choose a winning version. LFS payloads and submodule contents are not fetched.
7. **No source execution occurred during the prior audit.** No GitLab pipeline, GitHub workflow in the adapter repository, shell script, cross-provider sync, mirror operation, OTA operation, or materialization workflow was triggered as part of that source review.

## Preliminary findings from the refreshed source diff

The 15-commit comparison from `d971d675635b4ecea1bc2d84722bbe9161cb3d75` to `a551b7f8d3b1d6a5d01921cbd499aea17a7a0688` reports a broad change set, including new CI workflows, materialized provider snapshots, synchronization scripts, OTA tooling, and tests. A focused read-only inspection of the new template propagation path identified a concrete unresolved issue:

- `scripts/sync-template-gitlab.sh` builds its candidate list using `find . -type f`; it does not use the declared `MANIFEST_FILE` to enforce profile includes.
- Its exclusion matcher uses exact shell patterns for several directory names (for example `DOCS/`, `tests/`, and `dep-graph/`) rather than recursive path globs. Nested files therefore do not reliably match those exclusions.
- This can allow repository-specific or operational files to be included in consumer payloads if the write path is enabled. The script has dry-run and environment-variable gates, but those do not correct an overbroad payload selection.

**Disposition:** the refreshed pin remains unaudited and is not approved for live template propagation. The required remediation is a manifest-driven allowlist, normalized path validation, recursive exclusions, per-consumer profile evaluation, and offline tests proving that operational material and unrelated project trees cannot enter the payload. No source script was changed as part of this documentation/contract-only remediation.

This is a static source finding only. No script, workflow, GitLab pipeline, or provider endpoint was executed.

## Current MPEF decision

The adapter registration now pins `a551b7f8d3b1d6a5d01921cbd499aea17a7a0688` as the immutable observed branch head, while preserving `d971d675635b4ecea1bc2d84722bbe9161cb3d75` as the previously reviewed source commit. The source diff between those commits must be reviewed before any live collector or execution is considered. The current adapter capability remains offline snapshot ingestion only. Live discovery, credential access, provider writes, ref writes, mirror creation/propagation, conflict resolution, and pipeline dispatch remain disabled.

A future read-only collector must be implemented independently rather than invoking the existing scripts. It should use a dedicated read-only credential, explicit API endpoint allowlist, strict pagination and response bounds, timeouts, safe redirect handling, secret redaction, and deterministic fixture tests. Provider writes require a separate operation envelope and explicit authorization under the FSA authorization gate.

## Additional findings from the refreshed 15-commit diff

The read-only comparison from `d971d675635b4ecea1bc2d84722bbe9161cb3d75` to pinned source commit `a551b7f8d3b1d6a5d01921cbd499aea17a7a0688` contains 15 commits and a broad change set spanning CI workflows, provider snapshots, fork/mirror/template scripts, OTA tooling, cross-provider sync, and tests. Focused source inspection at the pinned commit identified these additional blockers:

1. **Mirror-chain overwrite:** `scripts/mirror-chain-gitlab.sh` uses wildcard branch and tag refspecs with `git push --force`. Its comment claims GitLab-only branches are preserved, but the actual refspecs do not exclude them. Destination refs can be overwritten.
2. **Fork fallback force-push:** `scripts/sync-all-forks-gitlab.sh` can force-push an upstream branch over a fork branch when adapter-local force/live-write flags are set. These flags are not a canonical #1011 operation-bound authorization.
3. **Cross-provider direct writes:** `scripts/variant-merge.py` includes GitHub contents PUT and GitLab file POST/PUT paths and can write directly to provider default branches after its local `--allow-live-writes` option. It does not implement the canonical #1011 verifier or complete writer interception.
4. **OTA mutation paths:** `scripts/ota-deliver-gitlab.sh` creates and pushes consumer OTA branches and opens MRs; `scripts/ota-discover-gitlab.sh` can update the registry, push a discovery branch, and open an MR. These are not read-only collection operations.
5. **Credential-bearing helper:** `scripts/gl-api.sh` requires `GITLAB_TOKEN` and wraps arbitrary HTTP methods; it must not be reused as an MPEF read-only transport.
6. **Template payload overreach:** the previously recorded `find . -type f` and ineffective recursive exclusion behavior remain a live-propagation blocker; the declared manifest is not the enforced candidate allowlist.

**Disposition:** the refreshed pin is not security-approved and none of these mutation paths may be activated by MPEF. MPEF remains offline snapshot analysis/recommendation-only. A future collector must be independently implemented as read-only with dedicated least-privilege credentials, endpoint allowlisting, pagination/response bounds, timeouts, safe redirect handling, secret redaction, and deterministic fixtures. Any writer must sit behind the canonical FSA #1011 cryptographic operation-bound decision and intercept every write path immediately before mutation. Mirror reconciliation additionally needs exact ref allowlists and non-force semantics; cross-provider changes should use an explicitly authorized review-branch/PR lifecycle rather than implicit default-branch writes.

This is static source review only. No adapter script, GitHub workflow, GitLab pipeline, credential, or provider endpoint was executed.
