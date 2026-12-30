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
- **0, design:** domain and database design (done), use cases, API outline, decision records, safety considerations.
- **1:** project folders and a first health check.
- **Later milestones:** not yet defined here.

## 8. Open questions
1. JPEG and PNG only, or also HEIC and RAW?
2. Is one Photo per distinct content acceptable?
3. Is pausing a scan in the MVP?
4. Are videos in scope?
5. `README.md` calls the project DeDupe and mentions videos, cloud storage, quality comparison and reclaiming space. Which of these apply? Reclaiming space by deleting files would conflict with section 4.
