# Photo Manager: Progress
Last updated: 2026-12-30

## Status
Milestones 0 (design) and 1 (folders, health check) complete. Milestone 2 (sources) approved, not started. No scanner yet.

## Done
- Read the project specification.
- Drafted `docs/architecture/domain-and-database-design.md`. **Approved by the user.**
- Updated `CLAUDE.md` with the repository and context cycle rules.
- Added `photo_manager_project_instructions.md` (a reconstruction, needs user review).
- Drafted `docs/architecture/use-cases.md`. **Approved by the user.**
- Drafted `docs/architecture/api-outline.md`. **Approved by the user.**
- Drafted `docs/architecture/safety-considerations.md`. **Approved by the user.**
- Decided previews: `docs/decisions/0002-temporary-previews.md`.
- Decided formats: `docs/decisions/0001-supported-formats.md`.
- Milestone 1: `backend/` and `frontend/`, `GET /api/health` (`docs/decisions/0003-project-layout.md`). Tested on Python 3.12 and Node 22; the user confirmed the page shows the back end running on this machine.
- Defined Milestone 2 (specification, section 7). Documents only; nothing was run.
- **Milestone 2 approved by the user**, with decisions 0004 to 0006.
- Changed decision 0006 at the user's request: the database lives in `database/` next to the repo.

## Run
- Back end, first time: `cd backend && python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'`
- Back end: `.venv/bin/python -m photo_manager` (tests: `.venv/bin/pytest`)
- Front end: `cd frontend && npm install && npm run dev`, then open http://127.0.0.1:5173

## Machine
- Ubuntu 26.10, Python 3.14.8
- git 2.55.0, Node 24.19.0, npm 11.16.0 (confirmed by the user).

## Drives (TO CHANGE: user will say later which hard disks the app will use; do not rely on this table)
| Label | Format | UUID | Mount |
|---|---|---|---|
| Expansion | exFAT | 0016-41DC | /run/media/vamsi-sai/Expansion |
| ADATA HD710 | NTFS | 969C396E9C3949CF | /mnt/adata-ro |

Read-only mounting not yet verified. Check:
`findmnt -no TARGET,OPTIONS <mount>` (options should start with `ro`).

## Waiting on
1. Review of the reconstructed specification.
2. Which drives the app will use.
3. Read-only check output for those drives (before scanning real photos).
4. File type counts:
   `find /run/media/vamsi-sai/Expansion /mnt/adata-ro -type f 2>/dev/null | sed -n 's/.*\.\([^./]*\)$/\1/p' | tr 'A-Z' 'a-z' | sort | uniq -c | sort -rn | head -30`

## Open design questions
1. Is one Photo per distinct content acceptable?

## Next
1. Milestone 2 task 1: domain and use cases for sources. Include the confirmation input from decision 0005 and add it to `docs/architecture/use-cases.md`.
2. In task 3, add the same input to `docs/architecture/api-outline.md`.
