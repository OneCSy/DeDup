# Photo Manager: Project Specification

> **Reconstruction, 2026-12-30. Not the original.** Built from `CLAUDE.md`, `PROGRESS.md`, `README.md` and the approved design. Requirements found only in the original are missing, and its section numbers (such as "section 19") are not preserved. Review before relying on it.

## 1. Goal
A local-first web app that finds duplicate photos across external hard drives and Google Takeout exports, and helps the user review them.

## 2. Sources
- External HDDs (which drives: to be confirmed).
- Google Takeout exports.

## 3. Functions
- Register a source and track whether it is available.
- Scan a source, recording progress and errors.
- Resume an interrupted scan.
- Find exact duplicates with SHA-256.
- Suggest visual duplicates with perceptual hashes.
- Show duplicate groups with the evidence for each.
- Record review decisions, including a preferred copy and "not duplicates".
- Show potential space savings.

Formats: JPEG, PNG, HEIC and RAW. Video comes later.

## 4. Safety requirements
- Never delete, move, rename or modify source photos.
- A decision is never permission to delete.
- A disconnected source is marked unavailable and keeps its history.
- Visual matches are suggestions, not proof.
- The app binds to 127.0.0.1 by default.
- Scans survive interruptions and bad files.

## 5. Technology
- Clean Architecture modular monolith; dependencies point inward.
- Python, FastAPI, SQLAlchemy, Alembic, SQLite.
- React, TypeScript.
- Ubuntu first; keep Windows possible.

## 6. Design
See `docs/architecture/domain-and-database-design.md` (approved). Don't build the scanner or API until the design is approved.

## 7. Milestones
- **0, design:** domain and database design, use cases, API outline, decision records, safety considerations (done).
- **1:** project folders and a first health check (done).
- **2, sources:** register sources, list them and check their availability (proposed, below).
- **Later milestones:** not yet defined here.

### Milestone 2: sources

**Goal:** the user can register a folder as a source in the browser, and see after a restart whether it is available.

**Tasks, one per session**
1. **Domain and use cases:** `PhotoSource`, `VolumeIdentity`, the repository and unit-of-work interfaces, `RegisterSource`, `ListSources` and `CheckSourceAvailability`. Tested with in-memory fakes.
2. **Storage and volumes:** SQLite with an Alembic migration for `photo_sources` only, its repository, and volume identification on Ubuntu behind an interface.
3. **API:** `POST /api/sources`, `GET /api/sources` and `POST /api/sources/{id}/check`, the error format, and the rule that POST requests must be JSON.
4. **Screen:** add a source, list sources and check one.

**Done when**
- A source is still listed after the app restarts.
- A missing or unreadable path is rejected.
- A root that overlaps another source, the database folder or the preview folder is rejected.
- A disconnected source shows `unavailable` and is kept.
- A different volume at the same path shows `identity_mismatch`.
- The same volume at a new mount path is found again, if the system can report it there.
- Tests show that registering and checking leave source contents and modification times unchanged.

**Not included:** scanning, hashing, photo and scan tables, duplicates, previews and removing a source.

Tests use temporary folders and simulated volumes, so the choice of drives does not block this milestone.

**To settle before the task that needs it**
- Task 1: the source types. Proposed: `external_drive` and `google_takeout`.
- Task 1: what happens when a volume has no UUID. Proposed: accept it only after the user confirms, and label it as identified by path alone.
- Task 2: where the database lives. Proposed: `~/.local/share/photo-manager/`.

## 8. Open questions
1. Is one Photo per distinct content acceptable?

Not in the MVP: pausing a scan, cloud storage and deleting files.
