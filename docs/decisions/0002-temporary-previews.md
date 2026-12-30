# 0002: Temporary photo previews

Date: 2026-12-30

**Decision:** Previews are converted when viewed and removed once the duplicate group is reviewed.

**Consequences**
- They are kept in `~/.cache/photo-manager/previews/`, never on a source drive or in the repo.
- Recording a review decision removes that group's previews.
- All previews are also removed at app startup and shutdown, which covers unreviewed groups and crashes.
- Viewing a group again converts its photos again and needs the source connected.
