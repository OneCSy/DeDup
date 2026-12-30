# 0007: Empty folder at a source path

Date: 2026-12-30. Proposed, awaiting the user's approval.

**Decision:** If another volume's folder at a source's path is empty, and the source's volume is not found elsewhere, the source is `unavailable`, not `identity_mismatch`.

**Consequences**
- A mount point folder left behind after unplugging (such as under `/mnt`) does not look like a wrong drive.
- A different drive whose matching folder is empty also shows `unavailable`.
