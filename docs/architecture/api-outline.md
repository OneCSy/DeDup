# Photo Manager: API Outline

Status: **draft, awaiting approval**. Builds on `use-cases.md`.

JSON over HTTP under `/api`, bound to 127.0.0.1. No endpoint writes to a source.

## Endpoints

| Method and path | Use case | Success |
|---|---|---|
| GET `/health` | none (app is running) | 200 |
| POST `/sources` | RegisterSource | 201 |
| GET `/sources` | ListSources | 200 |
| POST `/sources/{id}/check` | CheckSourceAvailability | 200 |
| POST `/sources/{id}/scans` | StartScan (`full_rehash`) | 202 |
| GET `/scans/{id}` | GetScanStatus | 200 |
| POST `/scans/{id}/resume` | ResumeScan | 202 |
| POST `/scans/{id}/cancel` | CancelScan | 200 |
| GET `/scans/{id}/errors` | ListScanErrors | 200 |
| POST `/detections/exact` | DetectExactDuplicates | 200 |
| POST `/detections/visual` | DetectVisualDuplicates (`algorithm`, `max_distance`) | 200 |
| GET `/groups` | ListDuplicateGroups (filters, `page`) | 200 |
| GET `/groups/{id}` | GetDuplicateGroup | 200 |
| POST `/groups/{id}/decisions` | RecordReviewDecision (`verdict`, `preferred_file_id`) | 201 |
| POST `/rejections/revoke` | RevokeRejection (`photo_a_id`, `photo_b_id`) | 200 |

RunScan runs in the background and RecoverScans runs at startup, so neither has an endpoint. The front end polls for scan status.

## Errors

Body: `{"code": "...", "message": "..."}`.

| Status | Meaning |
|---|---|
| 404 | Unknown id |
| 409 | State conflict: open scan exists, source unavailable or mismatched, overlapping root |
| 422 | Invalid input, including an unreadable path |

## Local safety

- Accept only local `Host` values, which guards against DNS rebinding.
- Require JSON for POST requests and do not enable CORS, so other websites cannot send them.

## Not yet covered

- Showing photos during review needs a preview use case. It would take a file id, never a path, and only read.
- Running detection is synchronous here. If it proves slow on real data, it becomes a background job.
