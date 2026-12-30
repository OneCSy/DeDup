# Photo Manager: Permanent Rules

Local-first web app that finds duplicate photos across external HDDs (which drives: to be confirmed) and Google Takeout exports and supports reviewing them. Full specification: `photo_manager_project_instructions.md`. Current state: `PROGRESS.md`.

## Safety
- Never delete, move, rename or modify source photos. Sources are read-only.
- A disconnected source is marked unavailable; keep its history.
- Visual matches are suggestions, not proof.
- Bind to 127.0.0.1 by default.
- Scans must survive interruptions and bad files.

## Architecture
- Clean Architecture modular monolith; dependencies point inward.
- Back end: Python, FastAPI, SQLAlchemy, Alembic, SQLite.
- Front end: React, TypeScript.
- SHA-256 for exact duplicates, perceptual hashes for visual candidates.
- Ubuntu first; keep Windows possible.
- Approved design: `docs/architecture/domain-and-database-design.md`.

## Way of working
- Design before code. Don't build the scanner or API until the design is approved.
- If requirements conflict, ask.
- Update `PROGRESS.md` at the end of each work session.

## Repository and context cycle
The GitHub repo is the source of truth. The user downloads generated files, commits, pushes and re-syncs the project.

- Read the current file before changing it. If it is not in context, ask for it; don't rebuild it from memory.
- Deliver complete files, not fragments, each with its path from the repo root.
- List every file added, changed or to be deleted, and suggest a commit message.
- Keep changes small: one task per session.
- Keep files short and focused. No generated reports, logs or duplicate notes in the repo.
- Record decisions in `docs/decisions/`, one short file each. Keep `PROGRESS.md` to current state and next steps.
- Say what was run and tested, and what was not.
- Don't assume earlier output was committed. Trust the synced repo.
- Never put photos, databases, secrets or `.env` files in the repo.
