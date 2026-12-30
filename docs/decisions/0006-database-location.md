# 0006: Database location

Date: 2026-12-30

**Decision:** The database is kept in a folder named `database`, outside the project repo and next to it.

**Consequences**
- The app finds the folder relative to the repo root (`../database/`), not the current working directory.
- It is never committed, and must be outside every source.
- A source that overlaps this folder is rejected.
- If the repo is moved, `database/` must be moved with it.
- The same layout works on Windows.
