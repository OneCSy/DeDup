# Photo Manager: Progress
Last updated: 2026-12-30

## Status
Milestone 0 (design). No application code yet.

## Done
- Read the project specification.
- Drafted `docs/architecture/domain-and-database-design.md` (spec section 19). **Approved by the user.**
- Updated `CLAUDE.md` with the repository and context cycle rules.

## Machine
- Ubuntu 26.10, Python 3.14.8
- git and node were not installed. Install command given, result not yet confirmed:
  `sudo apt install git nodejs npm python3-venv`

## Drives (TO CHANGE: user will say later which hard disks the app will use; do not rely on this table)
| Label | Format | UUID | Mount |
|---|---|---|---|
| Expansion | exFAT | 0016-41DC | /run/media/vamsi-sai/Expansion |
| ADATA HD710 | NTFS | 969C396E9C3949CF | /mnt/adata-ro |

Read-only mounting not yet verified. Check:
`findmnt -no TARGET,OPTIONS <mount>` (options should start with `ro`).

## Waiting on
1. Version check output after installing tools.
2. Read-only check output for both drives.
3. `photo_manager_project_instructions.md` added to the repo.
4. File type counts:
   `find /run/media/vamsi-sai/Expansion /mnt/adata-ro -type f 2>/dev/null | sed -n 's/.*\.\([^./]*\)$/\1/p' | tr 'A-Z' 'a-z' | sort | uniq -c | sort -rn | head -30`

## Open design questions
1. Formats: JPEG and PNG only, or also HEIC and RAW?
2. Is one Photo per distinct content acceptable?
3. Is pausing a scan in the MVP?
4. Are videos out of scope? `README.md` (name DeDupe) includes videos, cloud storage and reclaiming space, which conflicts with the current design.

## Next
1. Design approved (done).
2. Rest of Milestone 0: use cases, API outline, decision records, safety considerations.
3. Milestone 1: project folders and a first health check.
