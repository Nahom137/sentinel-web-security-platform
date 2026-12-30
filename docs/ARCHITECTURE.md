# Architecture (v0.1)

Layers: `api` (HTTP, validation) → `services` (business logic, scan modules) → `models`/`db` (persistence).
Scan modules never run directly from the API: they are queued as jobs and must pass the **scope gate**
(authorized target + allowlist + SSRF-safe resolution + rate/concurrency limits) first.

Core entities (Milestone 2): users, targets, target_authorizations, scans, assets, endpoints,
findings, evidence, finding_status_history, audit_log, schedules.

Milestones: 1 foundation · 2 DB/auth · 3 scope & authorization · 4 discovery · 5 assessment modules ·
6 correlation & scoring · 7 dashboard · 8 reporting · 9 testing/hardening · 10 docs, evaluation, release.

## Milestone 2: persistence, identity and audit

**Schema** (11 tables, one Alembic migration `0001`): `users`, `targets`, `target_authorizations`,
`scans`, `schedules`, `assets`, `endpoints`, `findings`, `evidence`, `finding_status_history`, `audit_log`.
Enums are stored as lowercase VARCHAR values (portable across PostgreSQL/SQLite). Findings carry a
`fingerprint` for cross-scan comparison; scans carry a `scope_snapshot` so runs are reproducible.

**Authentication:** email + password (Argon2id, min 12 chars with mixed case and a digit), short-lived
HS256 JWT (algorithm pinned, `exp`/`iat`/`sub` required). Role and active flag are re-read from the
database on every request, so deactivation and demotion take effect immediately. Login is generic on
failure, equalizes timing for unknown accounts, and locks an account for 15 minutes after 5 failures.

**RBAC:** `admin` (user management), `analyst`, `viewer`. Denied access is audited.

**Audit log:** append-only at the ORM layer (updates/deletes raise). This does not stop someone with
direct database access; a database-level trigger or separate write-only role is future work.

**Known limitations:** lockout counters and tokens are per-account only (no per-IP rate limiting yet,
no token revocation list or refresh tokens); the API has no CORS configuration until the frontend exists.
