# GitLab adapter registration

This is the first provider registration for FSA-MPEF. The requested source branch is retained and now pinned to its verified immutable head:

- Repository: `Interested-Deving-1896/fork-sync-all-gitlab`
- Branch: `unified/osp-ooc-global-root`
- Verified commit: `d971d675635b4ecea1bc2d84722bbe9161cb3d75`

The source tree at that commit was enumerated (19 tracked files; tree response not truncated) and reviewed for its CI entry points, API helper, materializer, cross-variant merge, mirror/fork/template/OTA scripts, registries, and tests. See [source audit](../../../docs/gitlab-source-audit.md).

The adapter remains registered for contract identity and captured-snapshot ingestion only. No live GitLab API client, credential handling, CI dispatch, mirror creation, or write operation is enabled. The immutable pin establishes provenance; it does not imply that the source scripts are safe to execute from MPEF. In particular, the source repository contains scheduled/manual write-capable automation requiring privileged provider credentials. MPEF must not invoke those workflows or scripts.

Before enabling live read-only discovery, define endpoint allowlists and implement a separate, minimal collector with read-only scopes, bounded pagination, timeouts, rate-limit handling, redirect/SSRF protections, response-size limits, secret redaction, provenance/freshness metadata, and fixture-backed tests. Do not reuse source automation scripts as a collector.
