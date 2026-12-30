# 0004: Source types

Date: 2026-12-30

**Decision:** A source is either `external_drive` or `google_takeout`.

**Consequences**
- The database accepts only these two values.
- A new type needs a migration.
