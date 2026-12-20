# Architecture (v0.1)

Layers: `api` (HTTP, validation) → `services` (business logic, scan modules) → `models`/`db` (persistence).
Scan modules never run directly from the API: they are queued as jobs and must pass the **scope gate**
(authorized target + allowlist + SSRF-safe resolution + rate/concurrency limits) first.

Core entities (Milestone 2): users, targets, target_authorizations, scans, assets, endpoints,
findings, evidence, finding_status_history, audit_log, schedules.

Milestones: 1 foundation · 2 DB/auth · 3 scope & authorization · 4 discovery · 5 assessment modules ·
6 correlation & scoring · 7 dashboard · 8 reporting · 9 testing/hardening · 10 docs, evaluation, release.
