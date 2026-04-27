---
phase: 4
slug: ux-hardening-docs
status: verified
threats_open: 0
asvs_level: 1
created: 2026-04-27
---

# Phase 4 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Browser UI → Next.js `/api/query/*` | Untrusted browser requests hit the proxy route handler | HTTP headers/body (potentially sensitive if forwarded) |
| Next.js `/api/query/*` → `query-api` | Server-side proxy connects to configured upstream | Query request/response payloads (non-secret note data; errors must not leak secrets) |
| Documentation → user actions | Docs influence commands and config users run | Commands/env vars (token values must not be printed) |

---

## Threat Register

| Threat ID | Category | Component | Disposition | Mitigation | Status |
|-----------|----------|-----------|-------------|------------|--------|
| T-04-01 | I (Information Disclosure) | UI error rendering | mitigate | Local mode suppresses token-missing messaging; no secrets in UI errors | closed |
| T-04-02 | T (Tampering) | `NEXT_PUBLIC_BACKEND_MODE` parsing | mitigate | Normalize/whitelist mode values (`auto|local|motherduck`) with safe default | closed |
| T-04-03 | I (Information Disclosure) | `/api/query/*` error payloads | mitigate | Do **not** reflect upstream bodies on non-2xx; return stable actionable JSON | closed |
| T-04-04 | D (Denial of Service) | `/api/query/*` upstream hangs | mitigate | `AbortController` timeout (15s) and stable 504 JSON | closed |
| T-04-05 | T (Tampering) | Proxy request forwarding | mitigate | Strip `authorization`/`cookie`/`proxy-authorization` (plus `host`) from forwarded headers | closed |
| T-04-06 | S (Spoofing) | Docs command guidance | mitigate | Use exact repo commands (`docker compose up`) and avoid ambiguous instructions | closed |
| T-04-07 | I (Information Disclosure) | Docs env var examples | mitigate | No real token values; explicitly label `NEXT_PUBLIC_MOTHERDUCK_TOKEN` as secret | closed |

*Status: open · closed*  
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

---

## Accepted Risks Log

No accepted risks.

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-04-27 | 7 | 7 | 0 | gsd-security-auditor + orchestrator |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-04-27

