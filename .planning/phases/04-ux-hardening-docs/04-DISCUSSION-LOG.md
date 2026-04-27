# Phase 4: UX hardening + docs - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.  
> Decisions are captured in `04-CONTEXT.md` — this log preserves alternatives considered.

**Date:** 2026-04-27  
**Phase:** 04-ux-hardening-docs  
**Areas discussed:** Local mode indicator (UX-01), Actionable Query API errors (UX-02), Docs scope + location (DOC-01)

---

## Local mode indicator (UX-01)

| Option | Description | Selected |
|--------|-------------|----------|
| Top banner | Like the existing warning/error banners; very obvious | |
| Header badge/pill | Always visible, low-noise | ✓ |
| Both | Badge always + banner only on first load | |
| You decide | Claude decides | |

**User's choice:** Header badge/pill  
**Notes:** Badge text chosen as "Local mode" (short).

---

## Actionable Query API errors (UX-02)

| Option | Description | Selected |
|--------|-------------|----------|
| Top banner | Red error; blocks the affected tab until fixed | |
| Inline panel | Inside the current tab; keeps rest of UI usable | ✓ |
| Both | Inline details + small top banner | |
| You decide | Claude decides | |

**User's choice:** Inline panel inside affected tab  
**Notes:** Error messaging should be actionable with concrete fix steps.

---

## Docs scope + location (DOC-01)

| Option | Description | Selected |
|--------|-------------|----------|
| Top-level README only | One-stop entrypoint | |
| web-app README only | Frontend-focused | |
| Both | Short top-level quickstart + deeper web-app docs | ✓ |
| You decide | Claude decides | |

**User's choice:** Both  
**Notes:** Use a practical structure: common flows + troubleshooting + env var table.

---

## Claude's Discretion

- Badge styling details (as long as it’s visible and consistent)
- Exact error copy (as long as it’s actionable)

## Deferred Ideas

None.
