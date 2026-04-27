# Phase 3: Local semantic + hidden connections - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.  
> Decisions are captured in `03-CONTEXT.md`.

**Date:** 2026-04-23  
**Phase:** 03-Local semantic + hidden connections  
**Areas discussed:** Semantic search flow + ownership

---

## Semantic search flow + ownership

| Option | Description | Selected |
|--------|-------------|----------|
| Flow 1 | Web app gets embedding via `/api/embed` → embed-server; then calls Query API `POST /search/semantic` with `{embedding, limit}` | ✓ |
| Flow 2 | Web app calls Query API with `{query_text}`; Query API calls embed-server internally | |
| Flow 3 | Web app embeds + ranks locally (no Query API semantic endpoint) | |

**User's choice:** Flow 1  
**Notes:** Query API owns semantic ranking; browser should not run ranking logic.

---

## Embed-server failure behavior

| Option | Description | Selected |
|--------|-------------|----------|
| Hard error | Show error + instructions; no semantic results | |
| Soft empty | Show empty results with a warning banner; browse/graph still works | ✓ |
| Fallback lexical | Fall back to title search and label it | |

**User's choice:** Soft empty

---

## Semantic result shape

| Option | Description | Selected |
|--------|-------------|----------|
| Minimal | slug + title + similarity score | ✓ |
| Snippet | short excerpt explaining the match | |
| Tags | include tags for display/filter | ✓ |
| Debug | chunk_id/raw distance behind dev-only flag | |

**User's choice:** Minimal + Tags

---

## Claude's Discretion

- Exact banner copy and presentation for embed-server failures.

## Deferred Ideas

- UX hardening beyond the warning banner is Phase 4 scope.

