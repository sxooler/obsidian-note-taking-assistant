---
phase: 2
slug: local-mode-data-access-browse-graph
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-23
---

# Phase 2 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.x (query-api) + next/jest (web-app, if present) |
| **Config file** | `pyproject.toml` (pytest) + `web-app/package.json` (frontend scripts) |
| **Quick run command** | `python -m pytest -q query-api` |
| **Full suite command** | `python -m pytest -q` |
| **Estimated runtime** | ~10-30 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest -q query-api`
- **After every plan wave:** Run `python -m pytest -q`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 60 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 02-01-01 | 01 | 1 | LOCAL-02 | T-02-01 | Deterministic backend selection; no token leak to proxy | unit | `cd web-app && npm test` (if configured) | ❌ W0 | ⬜ pending |
| 02-01-02 | 01 | 1 | LOCAL-01,LOCAL-03,LOCAL-04 | T-02-02 | Query API browsing endpoints stable and safe | unit/integration | `python -m pytest -q query-api` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `query-api/tests/test_browse_endpoints.py` — smoke tests for `/notes`, `/notes/search`, and graph endpoints (using a fixture DB or temporary DuckDB)
- [ ] `query-api/tests/conftest.py` — fixture that provides a minimal DuckDB file with required tables
- [ ] `web-app` test infrastructure — only if `npm test` exists and runs non-interactively; otherwise mark selection tests as “manual” for this phase

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| `docker compose up` shows non-empty notes list (seeded DB) | LOCAL-01 | UI + compose runtime | `docker compose up` → open `http://localhost:3000` → confirm `Notes (N)` with \(N>0\) |
| Selecting a note loads backlinks/forward-links/connections/shared-tags | LOCAL-04 | UI workflow | Click a note row → confirm each panel renders (counts shown, no error banner) |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 60s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
