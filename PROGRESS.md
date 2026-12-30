# Photo Manager: Progress
Last updated: 2026-12-30

## Status
Milestone 0 (design). No application code yet.

## Done
- Read the project specification.
- Drafted `docs/architecture/domain-and-database-design.md`. **Approved by the user.**
- Updated `CLAUDE.md` with the repository and context cycle rules.
- Added `photo_manager_project_instructions.md` (a reconstruction, needs user review).
- Drafted `docs/architecture/use-cases.md`. **Approved by the user.**
- Drafted `docs/architecture/api-outline.md`. **Approved by the user.**
- Decided previews: `docs/decisions/0002-temporary-previews.md`.
- Decided formats: `docs/decisions/0001-supported-formats.md`.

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
1. Review of the reconstructed specification.
2. Version check output after installing tools.
3. Read-only check output for both drives.
4. File type counts:
   `find /run/media/vamsi-sai/Expansion /mnt/adata-ro -type f 2>/dev/null | sed -n 's/.*\.\([^./]*\)$/\1/p' | tr 'A-Z' 'a-z' | sort | uniq -c | sort -rn | head -30`

## Open design questions
1. Is one Photo per distinct content acceptable?

## Next
1. Rest of Milestone 0: decision records, safety considerations.
2. Milestone 1: project folders and a first health check.
