# 0005: Volumes without a UUID

Date: 2026-12-30

**Decision:** A source on a volume with no UUID is registered only after the user confirms. It is labelled as identified by path alone.

**Consequences**
- `RegisterSource` needs a confirmation input.
- Such a source has no `volume_uuid`.
- A different volume at the same path cannot be detected, and a new mount path is not found automatically.
