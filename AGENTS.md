# Mufasa distribution agent instructions

Read [PROJECT_MAP.md](PROJECT_MAP.md) before touching release files.

- This is the **public distribution repository**. Do not write, merge, or import app engine source here. The private development repository is the source of truth; the private Mufasa edition preserves its own identity, branding, roster and storage. Obtain their approved working refs through the owner privately, not from guessed public repository names.
- Never edit a download, checksum, Claude skill, installation guide, release tag or website destination to resolve a code defect. Fix and test the private source first. Do not upload unpublished source, private commit IDs, repository URLs, private build logs or credentials to this public repository.
- Do not overwrite or delete the current preview, change repository visibility, or change the public playroom links. Preserve download availability and rollback references.
- The current preview is historical; it does not certify parity with current private development. A new release is blocked until the private parity review passes against the current upstream tips (both Mac and Windows), the private edition's intentional divergence is documented and approved, and native hosted builds/package tests pass.
- A release must have a fresh approved opaque parity receipt, exact SHA-256 checksums, and exact staged draft asset bytes. Follow [release governance](PROJECT_MAP.md#prospective-release-gate). Do not manufacture a receipt. A validation pass alone is not release approval. Only the owner-authorized release procedure may publish.
- Preserve signed/notarized versus unsigned preview distinctions. Physical acceptance, security warnings and user consent remain independent of packaging integrity. Never alter the user's computer or security settings as part of release preparation.

No tests, builds, installations, or deployments on the owner's laptop unless separately authorized; prefer cloud and hosted runners. Use separate branches/worktrees per task; do not modify existing work.
