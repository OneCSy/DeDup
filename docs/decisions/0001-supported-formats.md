# 0001: Supported formats

Date: 2026-12-30

**Decision:** The MVP supports JPEG, PNG, HEIC and RAW. Video comes later.

**Consequences**
- Exact duplicates (SHA-256) need no decoding.
- Visual matching and dimensions need HEIC and RAW decoders, still to be chosen.
- A RAW file and its JPEG are different content. They may be suggested as visual matches, never treated as exact duplicates.
