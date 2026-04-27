# Phase 1: Foundation hardening (devex + contract safety) - Context

**Gathered:** 2026-04-22
**Status:** Ready for planning
**Source:** Repository scan + codebase architecture notes

<domain>
## Phase Boundary

This phase delivers “project hardening” that makes the codebase safer to evolve:
- Reproducible local dev entrypoints
- Reduced drift risk between Python schema/embedding dimension and the web app query assumptions
- Basic CI-grade lint/test commands for Python + TypeScript

Out of scope:
- New user-facing features in the web UI
- New query modes or major algorithm changes
</domain>

<decisions>
## Implementation Decisions

### Packaging boundary
- Prefer installable Python package + console scripts over `sys.path` hacks in `scripts/*`.

### Contract enforcement
- Add a lightweight “schema/embedding dimension contract check” that can run locally/CI.

### Security baseline
- Ensure web-facing routes validate payloads and avoid SQL injection primitives; treat tokens as secrets and avoid logging them.
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Repo docs
- `README.md` — product overview + CLI commands + schema description
- `api/README.md` — embedding server deployment expectations
- `web-app/README.md` — web app env vars + runtime shape

### Codebase architecture notes
- `.planning/codebase/ARCHITECTURE.md` — boundaries and coupling risks
- `.planning/codebase/STACK.md` — stack, versions, tooling notes
</canonical_refs>

<specifics>
## Specific Ideas

- Standardize and document “one true” embedding dimension and propagate it across ingestion + web app queries.
- Make Phase 2+ AI/RAG features safer by adding minimal observability hooks now.
</specifics>

<deferred>
## Deferred Ideas

- Refactor duplicated SQL query logic across Python and TypeScript into a shared source (possible Phase 2+).
</deferred>

---

*Phase: 001-foundation-hardening*
*Context gathered: 2026-04-22*

