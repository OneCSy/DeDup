# Photo Manager: Domain Model and Database Design

Status: **approved**. Belongs in `docs/architecture/`.

## 1. Entities and value objects

| Entity | Responsibility |
|---|---|
| PhotoSource | A registered root, its identity and availability |
| Photo | One distinct byte content, wherever it is stored |
| PhotoFile | One physical copy at a source and relative path |
| PerceptualHash | A visual hash of a Photo, per algorithm and version |
| ScanSession | One scan's status and progress |
| ScanError | One failure during a scan |
| DuplicateGroup | Candidate copies, with the detection evidence |
| ReviewDecision | What the user decided, and when. Never permission to delete |

Value objects: `SourceId`, `Sha256`, `FileSize`, `Dimensions`, `RelativePath` (rejects absolute paths and `..`), `VolumeIdentity`, `FileStamp` (size and modification time), `FileFingerprint` (SHA-256 and size).

Domain services: `FingerprintReusePolicy`, `DuplicateDetectionPolicy`.

## 2. Relationships and cardinalities

- A PhotoSource has 0..n PhotoFiles and 0..n ScanSessions.
- A Photo has 1..n PhotoFiles. A PhotoFile has 0..1 Photo (none if it could not be read).
- A Photo has 0..n PerceptualHashes.
- A ScanSession has 0..n ScanErrors.
- A DuplicateGroup has 2..n PhotoFiles when created. A PhotoFile may be in several groups (one exact, one visual).
- A DuplicateGroup has 0..n ReviewDecisions. The latest is current.

## 3. Lifecycles

**PhotoSource:** `available` ⇄ `unavailable`. It becomes `identity_mismatch` if a different volume appears at the path. Sources are never deleted in the MVP.

**PhotoFile:**

- `present`: seen at the last completed check.
- `missing`: absent after a scan that finished with the source verified. Files under unreadable folders are not marked.
- `replaced`: different content now exists at that path. The old row is kept and a new one added.
- `missing` returns to `present` if the file reappears.

A disconnected source changes no file states.

**ScanSession:**

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running
    running --> paused
    paused --> running
    running --> interrupted
    interrupted --> running
    running --> completed
    running --> completed_with_errors
    running --> failed
    running --> cancelled
    queued --> cancelled
    paused --> cancelled
    interrupted --> cancelled
```

On startup, any `running` session becomes `interrupted`. Resuming walks the folders again and skips files already recorded in that session.

**Fingerprint reuse:** reuse only if source, path, size and nanosecond modification time all match. A user can force a full re-hash, because these checks cannot prove content is unchanged.

**DuplicateGroup:** `unreviewed` → `reviewed` or `not_duplicate`. If membership changes, it becomes `needs_review`.

## 4. SQLite tables

All `id` columns are UUID text primary keys. Times are UTC ISO 8601 text. Foreign keys are enforced (`PRAGMA foreign_keys=ON`) with no cascading deletes.

| Table | Columns | Constraints and indexes |
|---|---|---|
| photo_sources | id, name, source_type, root_path, volume_uuid?, path_in_volume?, availability, last_seen_at?, created_at | CHECK on type and availability; index (volume_uuid) |
| scan_sessions | id, source_id, status, started_at?, ended_at?, files_discovered, files_processed, files_skipped, error_count, failure_reason? | index (source_id, started_at); one `queued`, `running`, `paused` or `interrupted` session per source (partial unique) |
| photos | id, sha256, size_bytes, format?, width?, height?, decode_status | unique (sha256) |
| photo_files | id, source_id, photo_id?, relative_path, size_bytes, mtime_ns, status, captured_at?, metadata_status, first_seen_at, last_seen_session_id | unique (source_id, relative_path) where status ≠ `replaced`; index (photo_id), (last_seen_session_id) |
| perceptual_hashes | id, photo_id, algorithm, version, parameters, value | unique (photo_id, algorithm, version, parameters) |
| duplicate_groups | id, method, group_key, algorithm, version, max_distance?, review_status, created_at | unique (method, group_key, algorithm, version) |
| duplicate_group_members | group_id, photo_file_id, distance? | primary key (group_id, photo_file_id); index (photo_file_id) |
| review_decisions | id, group_id, verdict, preferred_file_id?, member_snapshot, decided_at | index (group_id, decided_at); append only |
| rejected_pairs | photo_a_id, photo_b_id, decided_at, revoked_at? | primary key (both ids); CHECK photo_a_id < photo_b_id |
| scan_errors | id, session_id, relative_path, stage, code, message, occurred_at | index (session_id) |

`rejected_pairs` keeps a "not duplicates" verdict in force even when visual groups are rebuilt.

## 5. ER diagram

```mermaid
erDiagram
    photo_sources ||--o{ scan_sessions : has
    photo_sources ||--o{ photo_files : contains
    scan_sessions ||--o{ scan_errors : records
    scan_sessions ||--o{ photo_files : last_saw
    photos |o--o{ photo_files : stored_as
    photos ||--o{ perceptual_hashes : has
    duplicate_groups ||--o{ duplicate_group_members : includes
    photo_files ||--o{ duplicate_group_members : joins
    duplicate_groups ||--o{ review_decisions : receives
    photo_files |o--o{ review_decisions : preferred_in
    photos ||--o{ rejected_pairs : first
    photos ||--o{ rejected_pairs : second
```

## 6. Repository interfaces

Defined as Python `Protocol` classes and used through a `UnitOfWork` that commits bounded batches.

| Interface | Methods |
|---|---|
| PhotoSourceRepository | add, get, list_all, save |
| ScanSessionRepository | add, get, find_open_for_source, mark_running_as_interrupted, save |
| PhotoFileRepository | find_current(source, path), add, save, mark_unseen_missing(session, excluded_prefixes) |
| PhotoRepository | get, find_by_sha256, add |
| DuplicateGroupRepository | find_by_key, save, list_page, get_details |
| ReviewDecisionRepository | append, latest_for_group |
| ScanErrorRepository | add, list_for_session |

## 7. Walkthrough: one exact duplicate on two HDDs

`trip/IMG_001.jpg` is on HDD 1 and `backup/beach.jpg` on HDD 2, with identical bytes.

1. Scanning HDD 1 hashes the file and creates Photo P and PhotoFile F1.
2. Scanning HDD 2 gets the same SHA-256, so it reuses P and creates F2.
3. Detection creates one group (`method=exact`, `group_key=sha256`) with F1 and F2.
4. The user prefers F1. A decision is appended. Both files stay untouched.
5. Potential savings: size × (present copies − 1), here one file's size.

## 8. Walkthrough: disconnect and reconnect

1. HDD 2 is unplugged. The availability check marks it `unavailable`.
2. F2 stays `present` (last known), and the group still shows it, labelled as disconnected.
3. A scan in progress becomes `interrupted`. Nothing is marked `missing`.
4. HDD 2 returns, possibly at a new mount path. It is matched by volume UUID and path within the volume, and `root_path` is updated.
5. The scan resumes. Only after it completes are unseen files marked `missing`.

## 9. Risks, assumptions and open questions

**Assumptions**

- One user, one running application instance.
- Registered roots may not overlap, so one file is never counted twice.
- Symbolic links are skipped and reported.

**Risks**

- Some filesystems or copies may lack a stable volume UUID. The user would then confirm the source manually.
- Linux filenames that are not valid UTF-8 are reported as scan errors in the MVP.
- Perceptual thresholds need calibration on real photos.
- Losing the database loses review history, so backups are needed.

**Open questions**

1. Which formats are needed: JPEG and PNG only, or also HEIC and RAW?
2. Is "one Photo per distinct content" acceptable? Resized copies are linked through groups, not merged.
3. Should pausing be in the MVP? It needs a PauseScan use case.
4. Are videos out of scope?

## Requirements check

| Requirement | How the design meets it |
|---|---|
| Read-only | No use case or interface writes to a source |
| Multi-source | Content (photos) is separate from location (photo_files) |
| Resumable | Batched commits, session states, per-file session marker |
| Duplicate review | Evidence on groups, append-only decisions, durable rejections |
