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


## Workflow and credential-boundary findings at the refreshed pin

Additional read-only inspection of the same pinned source commit found:

1. **Write-enabled materialization workflow:** `.github/workflows/materialize-global-unified-root.yml` runs on pushes to `unified/osp-ooc-global-root` and supports `workflow_dispatch`. It grants `contents: write` and `pull-requests: write`, then pushes a generated branch and opens a draft PR with `github.token`. This is a provider-write workflow, not an offline validation action. It was not dispatched.
2. **GitLab CI dry-run override:** mutation-capable GitLab CI jobs set `DRY_RUN: "true"`, but this is a job default and can be overridden by higher-precedence pipeline/project/group/instance variables. The called scripts accept local live-write flags. The default therefore does not establish a fail-closed global authorization boundary.
3. **Manual OTA opt-in write:** the web-triggered `ota-opt-in` job writes `.ota/config.yml`, commits it, and pushes with `GITLAB_TOKEN` when `ALLOW_OTA_OPT_IN=true`.
4. **Credential destination is caller-selected:** `scripts/ota-payload-build-gitlab.py` constructs an HTTP Authorization extraheader for the host parsed from `target_url` without first requiring that host to match an explicit trusted GitLab origin allowlist. This creates a credential-disclosure risk under an untrusted/misconfigured target URL. Validate scheme, host, port, and redirects before attaching credentials; test that secrets never cross trusted-origin boundaries.
5. **Materialization workflow side effects:** the materializer fetches remote branch refs and recreates its output directory; the enclosing workflow publishes a branch and PR. It is not a side-effect-free collector.

These findings are static and do not establish that any pipeline ran. Keep workflow dispatch, pipeline-variable changes, protected variables, and all provider writes outside MPEF's offline snapshot-analysis capability. Any future activation requires canonical #1011 operation-bound authorization, immutable plan/head binding, complete writer interception, least-privilege token permissions, and trusted-origin enforcement.


## Additional cross-variant CI writer chain

The pinned adapter's `.gitlab-ci.yml` also defines a `sync-to-github` job for default-branch changes to shared OTA registry/blocklist files, scheduled reconciliation, and manual web pipelines. It invokes `scripts/sync-variant-gitlab-to-github.sh`, which requires both `GH_TOKEN` and `GITLAB_TOKEN`; when `DRY_RUN=false` and `ALLOW_LIVE_WRITES=true`, it invokes `variant-merge.py` with `--allow-live-writes`. In the GitLab-to-GitHub direction, that script can update the GitHub default branch through the Contents API. The CI job's `DRY_RUN: "true"` is a default, not a non-bypassable authorization boundary.

This is an additional cross-provider writer and credential-bearing workflow. It remains blocked from MPEF: do not schedule or dispatch it as collection. Future use requires the canonical FSA #1011 operation-bound decision, exact repository/ref/file/direction/plan binding, immediate pre-write verification, least-privilege credentials, and elimination of CI variable precedence as authorization. Static inspection only; no job, token, pipeline, or provider endpoint was executed.


## MPEF validation workflow hardening observations

Read-only inspection of the MPEF repository's current `.github/workflows/mpef-offline-validation.yml` and `.github/workflows/validate.yml` found both workflows explicitly grant only `contents: read`. Their jobs download a source archive for the exact `GITHUB_SHA`, then extract it using Python's `tarfile` data filter before running offline tests. This avoids the SHA-1 checkout limitation of this SHA-256-object-format repository.

The following hardening items remain:

1. **Authenticated redirect boundary:** both workflows pass a bearer `Authorization` header to the GitHub API tarball endpoint and use `curl --location`. The workflow does not itself validate the redirect destination against an explicit allowlist. This inspection does not establish that the token is forwarded to an untrusted host; it identifies the absence of an explicit destination policy and a regression test proving credential non-forwarding. Constrain expected redirect origins and test the redirect chain with a local fixture or equivalent deterministic harness.
2. **Dependency reproducibility:** both workflows install `jsonschema>=4.22,<5`, which allows the resolved package version to change over time. Use a reviewed lock/pin (and hashes where practical) so the same source commit does not silently acquire a different test dependency.
3. **Floating action reference:** `validate.yml` uses `actions/setup-python@v5`; pin it to a reviewed full commit SHA. The separate `mpef-offline-validation.yml` already uses a full SHA for that action.
4. **Manual trigger is not an authorization channel:** `validate.yml` includes `workflow_dispatch`, but the workflow is read-only by declared permissions. Dispatch remains outside the current offline-only scope; no workflow was dispatched during this audit.

The PR-event workflows are appropriate candidates for exact-head validation once their branch divergence is reconciled through an explicitly authorized, reviewable process. At the time of this audit, no exact-head run or commit status was returned for PR #16. No test pass is claimed.


## Additional adapter workflow inventory

The pinned adapter source also contains `.github/workflows/staged-union-validation.yml`. Static inspection shows a pull-request trigger limited to the staged integration branch and relevant paths, a push trigger for named validation branches, and explicit `contents: read` permissions. It runs the staged-union contract test only. It does not use `pull_request_target` or declare provider-write permissions in the inspected file.

The workflow nevertheless uses floating `actions/checkout@v4` and `actions/setup-python@v5` references and has no explicit job timeout. Pin both actions to reviewed full SHAs and set a bounded timeout. This is a CI hardening item, not a live mutation path. It was not dispatched.


## Template propagation and API-origin blockers

A further read-only inspection of the pinned adapter's `scripts/sync-template-gitlab.sh`, `scripts/gl-api.sh`, and `config/template-manifest.yml` identified additional blockers to any future live collection or propagation:

1. **The declared manifest is not enforced.** The GitLab template script sets `MANIFEST_FILE` but does not parse it or apply its profile include/exclude rules. It enumerates candidate payloads using `find . -type f`, so the manifest does not constrain what is eligible for propagation.
2. **Directory exclusions are not recursive.** The helper uses shell `case` matching against entries such as `DOCS/`, `tests/`, and `node_modules/`. Those patterns do not match descendants such as `DOCS/guide.md` or `tests/test_case.py`. Operational docs, tests, and nested content can therefore enter the candidate set despite the stated exclusions.
3. **The propagation scope is overbroad.** The candidate walk includes regular files across the working tree, with only a small set of direct exclusions. Because the script can create or replace consumer files on each consumer's default branch, an incorrect candidate set can propagate repository-specific or operational material.
4. **The authenticated API origin is configurable.** `gl-api.sh` builds its API base from `GITLAB_URL` and sends `PRIVATE-TOKEN` to that origin without enforcing an explicit HTTPS scheme/host/port allowlist. A mistaken or compromised setting can send the credential to an unintended host. This is a static code-path finding; no request was made.
5. **Per-file write failures are not reflected in the final failure count.** The template loop logs a failed file write but does not increment the declared `failed` counter for that error. The consumer may be counted as synced and the script may exit successfully despite incomplete propagation.

**Required remediation before any future activation:** build candidates only from a validated manifest allowlist using a real YAML parser; normalize paths and reject absolute paths, traversal, symlink escapes, and special files; implement recursive exclusions; validate the authenticated API origin before sending credentials; and fail the consumer/job closed on any file-write error. Add deterministic tests for nested exclusions, unlisted files, malformed manifests, path/symlink attacks, untrusted API origins, and partial-write failures.

No template sync, GitLab API request, token use, or provider write was executed. MPEF remains offline snapshot analysis/recommendation-only, and these findings do not grant execution authority.
