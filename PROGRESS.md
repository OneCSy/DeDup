# Photo Manager: Progress
Last updated: 2026-12-30

## Status
Milestones 0 (design) and 1 (folders, health check) complete. Milestone 2 (sources): task 1 of 4 done. No scanner yet.

## Done
- Milestone 0: specification (a reconstruction, needs user review), design, use cases, API outline and safety considerations. Design documents approved.
- Milestone 1: `backend/` and `frontend/`, `GET /api/health`. Tested on Python 3.12 and Node 22; the user confirmed the page works on this machine.
- Milestone 2 approved, with decisions 0004 to 0006.
- Milestone 2 task 1: `PhotoSource`, `VolumeIdentity`, ports, `RegisterSource`, `ListSources`, `CheckSourceAvailability`. 20 tests with in-memory fakes pass on Python 3.12; not yet run on 3.14.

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
5. Approval of decision 0007.

## Open design questions
1. Is one Photo per distinct content acceptable?
2. Path overlap is checked against a source's last known path, even while it is disconnected. A different drive mounted at that same path cannot be registered. Keep this?

## Next
1. Milestone 2 task 2: SQLite, Alembic migration for `photo_sources`, its repository, and Ubuntu volume identification (`VolumeProbe`).
2. In task 3, add the confirmation input to `docs/architecture/api-outline.md`.
