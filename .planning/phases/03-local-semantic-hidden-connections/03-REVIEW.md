---
phase: 03-local-semantic-hidden-connections
reviewed: 2026-04-23T00:00:00Z
depth: standard
files_reviewed: 7
files_reviewed_list:
  - query-api/query_api/main.py
  - query-api/tests/conftest.py
  - query-api/tests/test_semantic_endpoints.py
  - web-app/app/page.tsx
  - web-app/lib/motherduck.ts
  - web-app/lib/embedFailure.ts
  - web-app/lib/embedFailure.test.ts
findings:
  critical: 1
  warning: 3
  info: 3
  total: 7
status: issues_found
---

# Phase 03: Code Review Report

**Reviewed:** 2026-04-23  
**Depth:** standard  
**Files Reviewed:** 7  
**Status:** issues_found

## Summary

Reviewed the Query API semantic/hidden endpoints plus the Next.js UI + MotherDuck adapter. Main concerns are (1) **client/server type contract drift** (nullable fields treated as required), (2) a **runtime null bug** when embedding the selected note’s title, and (3) **unhandled zero-vector embeddings** producing invalid similarity scores.

## Critical Issues

### CR-01: API contract mismatch (nullable fields) can crash UI / mis-handle data

**File:** `web-app/lib/motherduck.ts:2-31`  
**Issue:** `Note` and `SearchResult` types declare fields as non-nullable (`title`, `content`, `word_count`, `tags`), but the Query API models allow `title`, `content`, and `word_count` to be `null` and `tags` is synthesized via `COALESCE` in SQL only for search results. This creates a silent contract drift: the UI assumes strings/numbers exist and passes them to other routines (e.g., embedding fetch), which can throw at runtime and is hard to diagnose because TypeScript won’t warn.  
**Fix:**

```typescript
// Align client types with Query API response models.
export interface Note {
  note_id: number;
  slug: string;
  title: string | null;
  content: string | null;
  tags: string[]; // keep as array but default defensively at decode boundaries
  word_count: number | null;
}

export interface SearchResult {
  note_id: number;
  slug: string;
  title: string | null;
  tags: string[]; // ensure populated by query (see WR-02)
  chunk_content: string;
  similarity: number;
}
```

Also ensure every fetch path normalizes nulls/undefined at the boundary (e.g., `title ?? "(untitled)"`, `tags ?? []`).

## Warnings

### WR-01: `selectedNote.title` may be null/undefined when requesting embeddings

**File:** `web-app/app/page.tsx:200-216`  
**Issue:** `handleHiddenConnections()` calls `getEmbedding(selectedNote.title)`, but `selectedNote.title` is not guaranteed to be present (Query API allows `title: null`). If `title` is `null`, `JSON.stringify({ text })` will send `null`, and `/api/embed` may 400/500. This manifests as flaky UX (“Hidden connections search failed”) and is preventable.  
**Fix:**

```typescript
const queryText = (selectedNote.title ?? selectedNote.slug).trim();
if (!queryText) {
  setError("Selected note has no title/slug to embed");
  return;
}
const embedding = await getEmbedding(queryText);
```

### WR-02: MotherDuck semantic/hidden queries do not return `tags` but `SearchResult` expects them

**File:** `web-app/lib/motherduck.ts:326-379`, `web-app/lib/motherduck.ts:381-441`  
**Issue:** In MotherDuck mode, both `semanticSearch()` and `findHiddenConnections()` SELECT omit `tags`, yet the return type is `Promise<SearchResult[]>` where `SearchResult.tags` is required. This can propagate `tags === undefined` into the UI or other code, causing runtime errors depending on usage.  
**Fix:**

```sql
SELECT
  s.note_id,
  n.slug,
  n.title,
  COALESCE(n.tags, []::VARCHAR[]) as tags,
  s.chunk_content,
  s.similarity
...
```

and keep the local-mode normalization (`tags ?? []`) for extra safety.

### WR-03: Zero-vector embeddings can yield invalid similarity (division by zero)

**File:** `query-api/query_api/main.py:321-369`, `query-api/query_api/main.py:373-435`  
**Issue:** Cosine similarity divides by \(\|e\|\|q\|\) without guarding against a zero-norm query vector. If clients submit an all-zero embedding (or one with NaN/Inf), DuckDB expressions may produce `NaN`/`Inf`, resulting in unstable ordering and confusing output.  
**Fix:**
- Validate request embeddings server-side: reject non-finite values and reject near-zero norm vectors.
- Or clamp denominator with epsilon.

Example approach (conceptual):
- Compute sum of squares in Python and `400` if norm is 0 or non-finite.

## Info

### IN-01: Silent `except Exception: pass` hides operational failures (vss install/load)

**File:** `query-api/query_api/main.py:24-31`  
**Issue:** Swallowing all exceptions when installing/loading `vss` makes failures invisible and can lead to later “mysterious” 500s in semantic endpoints.  
**Fix:** Log at least a warning with exception details, or scope the exception to known DuckDB errors.

### IN-02: Silent fallback embedding dimension can mask schema/config drift

**File:** `query-api/query_api/main.py:35-45`  
**Issue:** `_embedding_dim()` returns `1024` on any failure (including missing `metadata` table). That can turn a genuine schema/config issue into a downstream “dimension mismatch” or wrong-cast behavior.  
**Fix:** Only fall back when the key is missing; otherwise surface an error or log loudly.

### IN-03: Test import path mutation may leak across test sessions

**File:** `query-api/tests/conftest.py:7-14`  
**Issue:** `pytest_configure()` unconditionally prepends to `sys.path`. It’s a pragmatic local fix, but can affect other test runs if this repository becomes a mono-repo with more packages.  
**Fix:** Prefer editable install / `PYTHONPATH` in test config, or guard the insertion to avoid duplicates and only when needed.

---

_Reviewed: 2026-04-23_  
_Reviewer: Claude (gsd-code-reviewer)_  
_Depth: standard_

