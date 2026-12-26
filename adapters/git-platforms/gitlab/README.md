# GitLab adapter registration

This is the first provider registration for FSA-MPEF. Its source is explicitly pinned to:

- Repository: `Interested-Deving-1896/fork-sync-all-gitlab`
- Branch: `unified/osp-ooc-global-root`

The branch name is the requested source pin, but it is not immutable. The current connector inspection confirmed the branch exists and that its `.gitlab-ci.yml` is readable. It did not establish the branch head commit SHA or fully audit every file on that branch. Therefore the manifest leaves `immutable_commit` null and marks source verification false.

The adapter is registered for contract identity and captured-snapshot ingestion only. No live GitLab API client, credential handling, CI dispatch, mirror creation, or write operation is enabled. Before enabling live read-only discovery, verify and record the source commit SHA, review the complete adapter source, define endpoint allowlists, and add fixture-backed pagination and redaction tests.
