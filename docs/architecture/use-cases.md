# Photo Manager: Use Cases

Status: **approved**. Builds on `domain-and-database-design.md`.

One user. No use case writes to a source.

## Sources

| Use case | Input | Result | Rules and failures |
|---|---|---|---|
| RegisterSource | name, type, root path, confirm path only (default no) | New PhotoSource | Reject a blank name, a relative, missing or unreadable path, and a root overlapping another source, the database folder or the preview folder. A volume with no UUID needs the confirmation |
| ListSources | none | Sources with availability | |
| CheckSourceAvailability | source | `available`, `unavailable` or `identity_mismatch` | Updates `root_path` if the same volume is found at a new mount. An empty folder of another volume counts as `unavailable`. Changes no file states |

## Scanning

| Use case | Input | Result | Rules and failures |
|---|---|---|---|
| StartScan | source, full re-hash flag | Queued ScanSession | Source must be available. One open session per source |
| RunScan | session | Files, Photos, hashes and errors recorded | Commits in batches. A bad file records a ScanError and the scan goes on. A lost source means `interrupted` |
| ResumeScan | interrupted session | Session running again | Source must be verified again. Skips files already recorded in the session |
| CancelScan | open session | `cancelled` | Keeps what was recorded. Marks nothing `missing` |
| RecoverScans | app startup | `running` sessions become `interrupted` | |
| GetScanStatus | session | Status and counts | |
| ListScanErrors | session | Errors | |

RunScan marks unseen files `missing` only when it finishes (`completed` or `completed_with_errors`) with the source verified, and never under unreadable folders.

## Duplicates and review

| Use case | Input | Result | Rules and failures |
|---|---|---|---|
| DetectExactDuplicates | none | Exact groups | A group needs 2 or more files. Changed membership means `needs_review` |
| DetectVisualDuplicates | algorithm, maximum distance | Visual groups | Suggestions only. Respects rejected pairs |
| ListDuplicateGroups | filters, page | Groups with potential savings | |
| GetDuplicateGroup | group | Files, evidence, availability, latest decision | |
| RecordReviewDecision | group, verdict, preferred file? | Appended decision | Preferred file must be a member. Never changes a source file. Removes the group's temporary previews |
| GetPhotoPreview | file | Image the browser can show | Converted when requested, only reads the source. Fails if the source is unavailable or the file cannot be decoded |
| RevokeRejection | pair of photos | Pair can be suggested again | Keeps the history |

`not_duplicate` applies to visual groups only, because files in an exact group have identical bytes.

## Not in the MVP

Deleting or moving files, removing a source, videos (later), pausing a scan and cloud storage.
