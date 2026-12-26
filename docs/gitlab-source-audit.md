# GitLab adapter source audit

## Identity and immutable provenance

- Repository: `Interested-Deving-1896/fork-sync-all-gitlab`
- Requested branch: `unified/osp-ooc-global-root`
- Verified branch-head commit: `d971d675635b4ecea1bc2d84722bbe9161cb3d75`
- Tree enumeration: complete, 19 tracked files, not truncated.
- Audit method: read-only GitHub repository tree and raw-file inspection at the immutable commit. No source workflow or script was executed.

## Source layout reviewed

The inspected tree contains:

- `.gitlab-ci.yml` and `.github/workflows/materialize-global-unified-root.yml`;
- `AGENTS.md`, `integration/README-global-unified-root.md`, and `integration/global-unified-root.json`;
- GitLab API helper `scripts/gl-api.sh`;
- four-source materializer `scripts/materialize_global_root.py`;
- fork, mirror-chain, template, OTA delivery/discovery, cross-variant sync, and merge scripts;
- OTA blocklist/registry and template-consumer configuration;
- materializer unit tests.

## Operational findings

1. **The repository is not a read-only adapter.** Its declared purpose includes fork synchronization, mirror-chain management, template propagation, OTA delivery/discovery, and cross-variant synchronization.
2. **GitLab CI can perform writes.** The CI configuration defines scheduled and manually startable jobs for fork sync, mirror-chain pushes, template propagation, OTA delivery/discovery, and GitLab-to-GitHub synchronization. The repository guidance states that its GitLab token needs `api` and `write_repository` scopes.
3. **Cross-variant code can write to both providers.** `scripts/variant-merge.py` contains GitHub PUT and GitLab POST/PUT paths. Its `--dry-run` flag is opt-in, not a default safety boundary. It must not be called by MPEF.
4. **The GitLab API helper is credential-bearing and mutating-capable.** `scripts/gl-api.sh` requires `GITLAB_TOKEN` and wraps arbitrary HTTP methods; it is not suitable as a read-only MPEF client.
5. **The global-root workflow is manually dispatched and write-enabled.** It declares `contents: write` and `pull-requests: write`, materializes four branch trees, then pushes a generated branch and opens a draft PR. It does not update the four source branches, but it is still a provider write workflow and was not dispatched.
6. **Materialization is distinct from reconciliation.** The Python materializer fetches the four named branches, records resolved commit IDs, preserves each source in its own namespace, records file digests/modes/symlinks/gitlinks/LFS pointers, and emits path/conflict/provenance reports. It does not choose a winning version. LFS payloads and submodule contents are explicitly not fetched.
7. **No source execution occurred.** No GitLab pipeline, GitHub workflow in the adapter repository, shell script, cross-provider sync, mirror operation, OTA operation, or materialization workflow was triggered.

## MPEF decision

The source commit is now recorded as an immutable provenance pin, alongside the requested branch name. The current adapter capability remains offline snapshot ingestion only. Live discovery, credential access, provider writes, ref writes, mirror creation/propagation, conflict resolution, and pipeline dispatch remain disabled.

A future read-only collector must be implemented independently rather than invoking the existing scripts. It should use a dedicated read-only credential, explicit API endpoint allowlist, strict pagination and response bounds, timeouts, safe redirect handling, secret redaction, and deterministic fixture tests. Provider writes require a separate operation envelope and explicit authorization under the FSA authorization gate.
