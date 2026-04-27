# Phase 04 — ux-hardening-docs — Security Verification (ASVS L1)

Config:
- asvs_level: 1
- block_on: high

Scope:
- Verify ONLY threats declared in Phase 04 plans (04-01..04-03).
- Do not scan for new threats.

## Threat Verification

### T-04-01 — I (Information Disclosure) — `web-app/app/page.tsx` error rendering — mitigate

Status: **CLOSED**

Evidence:
- Local-mode UI path uses a stable mode resolver and renders the `"Local mode"` pill only when local mode resolves true:
  - `web-app/app/page.tsx` L87-L89, L323-L327
- The MotherDuck token-related error is not emitted in local-mode paths:
  - `web-app/lib/motherduck.ts` gates token-specific requirement messaging to explicit `NEXT_PUBLIC_BACKEND_MODE=motherduck`:
    - `web-app/lib/motherduck.ts` L142-L150
  - Local mode avoids calling `getConnection()` by routing through Query API when `shouldUseMotherDuck()` is false:
    - `web-app/lib/motherduck.ts` L75-L80, L201-L206

### T-04-02 — T (Tampering) — `NEXT_PUBLIC_BACKEND_MODE` parsing — mitigate

Status: **CLOSED**

Evidence:
- Mode string is normalized and constrained to `"auto" | "local" | "motherduck"` with safe default `"auto"`:
  - `web-app/lib/motherduck.ts` L65-L73

### T-04-03 — I (Information Disclosure) — `/api/query/*` error payloads — mitigate

Status: **CLOSED**

Expected mitigation:
- “Return actionable messages referencing safe env vars (`QUERY_API_URL`) but never include secrets/tokens; avoid reflecting upstream bodies on failures.”

Evidence:
- The proxy only passes through upstream bodies on success (`upstream.ok`); non-2xx responses return a stable, non-reflective JSON envelope:
  - `web-app/app/api/query/[...path]/route.ts` L37-L47
- Network/timeout failures return stable JSON with actionable guidance (includes `docker compose up` and `QUERY_API_URL`) without including secrets/tokens:
  - `web-app/app/api/query/[...path]/route.ts` L60-L90

### T-04-04 — D (Denial of Service) — `/api/query/*` upstream hangs — mitigate

Status: **CLOSED**

Evidence:
- Upstream timeout implemented via `AbortController` (15s) and returns stable JSON with HTTP 504:
  - `web-app/app/api/query/[...path]/route.ts` L4-L5, L27-L29, L43-L50

### T-04-05 — T (Tampering) — Proxy request forwarding — mitigate

Status: **CLOSED**

Expected mitigation:
- “Remove host header; avoid forwarding auth headers/cookies; safe content-type passthrough.”

Evidence:
- The proxy explicitly removes the `host` header:
  - `web-app/app/api/query/[...path]/route.ts` L17-L19
- The proxy explicitly strips auth context headers from the inbound request before forwarding (`authorization`, `cookie`, `proxy-authorization`):
  - `web-app/app/api/query/[...path]/route.ts` L19-L24
- Successful responses preserve upstream `content-type` (fallback `application/json`):
  - `web-app/app/api/query/[...path]/route.ts` L51-L56

### T-04-06 — S (Spoofing) — Docs command guidance — mitigate

Status: **CLOSED**

Evidence:
- Root docs recommend the exact repo command `docker compose up` as primary local path:
  - `README.md` L20-L31
- Web app docs recommend `docker compose up` from repo root:
  - `web-app/README.md` L5-L12

### T-04-07 — I (Information Disclosure) — Docs env var examples — mitigate

Status: **CLOSED**

Evidence:
- Docs do not contain real token values; they use a placeholder and label it as a secret:
  - `web-app/README.md` L40-L49

## Unregistered Flags

None found in Phase 04 summaries (no `## Threat Flags` sections present).

