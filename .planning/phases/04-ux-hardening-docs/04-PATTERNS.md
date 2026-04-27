# Phase 4: UX hardening + docs - Pattern Map

**Mapped:** 2026-04-27  
**Files analyzed:** 5  
**Analogs found:** 3 / 5

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `web-app/app/page.tsx` | component (Next.js client page) | request-response (UI ↔ route handlers) | `web-app/app/page.tsx` | exact (existing banner + tab UI patterns) |
| `web-app/lib/motherduck.ts` | service/utility (data access) | request-response + CRUD | `web-app/lib/motherduck.ts` | exact (mode + Query API wrapper already here) |
| `web-app/app/api/query/[...path]/route.ts` | middleware/proxy (route handler) | request-response (proxy upstream) | `web-app/app/api/embed/route.ts` | role-match (proxy-side actionable errors) |
| `README.md` | docs | docs | none | no-analog (content-only) |
| `web-app/README.md` | docs | docs | none | no-analog (content-only) |

## Pattern Assignments

### `web-app/app/page.tsx` (component, request-response)

**Analog:** `web-app/app/page.tsx` (existing top-level warning/error banners + tab selection)

**Imports + data-access wiring** (lines 3-18):
```ts
import { useState, useEffect, useCallback } from "react";
import {
  listNotes,
  searchNotesByTitle,
  getBacklinks,
  getForwardLinks,
  getConnections,
  getSharedTags,
  semanticSearch,
  findHiddenConnections,
  Note,
  SearchResult,
  Connection,
} from "../lib/motherduck";
import { classifyEmbedFailure } from "../lib/embedFailure";
```

**Global warning + error banner pattern** (lines 267-289):
```ts
{warning && (
  <div className="mb-4 p-3 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-lg text-amber-900 dark:text-amber-100 text-sm">
    {warning}
    <button
      onClick={() => setWarning(null)}
      className="ml-2 underline hover:no-underline"
    >
      Dismiss
    </button>
  </div>
)}
{error && (
  <div className="mb-4 p-3 bg-red-100 dark:bg-red-900/30 border border-red-300 dark:border-red-800 rounded-lg text-red-700 dark:text-red-300 text-sm">
    {error}
    <button
      onClick={() => setError(null)}
      className="ml-2 underline hover:no-underline"
    >
      Dismiss
    </button>
  </div>
)}
```

**Soft-failure handling pattern (Semantic tab)** (lines 178-197):
```ts
try {
  const embedding = await getEmbedding(semanticQuery);
  const results = await semanticSearch(embedding, 10);
  setSemanticResults(results);
} catch (err) {
  const soft = classifyEmbedFailure(err);
  if (soft) {
    setSemanticResults([]);
    setWarning(soft.message);
    return;
  }
  setError(err instanceof Error ? err.message : "Semantic search failed");
} finally {
  setLoading(false);
}
```

**Tab selection UI pattern** (lines 245-265):
```ts
<nav className="border-b border-[var(--border)] bg-[var(--bg-header)]">
  <div className="max-w-6xl mx-auto px-4">
    <div className="flex gap-4">
      {(["browse", "semantic", "hidden"] as Tab[]).map((t) => (
        <button
          key={t}
          onClick={() => setTab(t)}
          className={`py-3 px-4 text-sm font-medium border-b-2 transition-colors ${
            tab === t
              ? "border-[var(--accent)] text-[var(--accent)]"
              : "border-transparent text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
          }`}
        >
          {t === "browse" && "Browse & Links"}
          {t === "semantic" && "Semantic Search"}
          {t === "hidden" && "Hidden Connections"}
        </button>
      ))}
    </div>
  </div>
</nav>
```

**Notes for Phase 4 planner (copy-paste intent):**
- The global `error` banner currently centralizes errors for all tabs; Phase 4’s “Query API unreachable” UX wants **tab-scoped inline panels** (Browse/Semantic/Hidden) while keeping the rest of UI usable.
- Existing “banner w/ dismiss button” is a good styling baseline for inline panels (reusing Tailwind utility style vocabulary).

---

### `web-app/lib/motherduck.ts` (service/utility, request-response + CRUD)

**Analog:** `web-app/lib/motherduck.ts` (already centralizes backend mode + Query API wrapper)

**Backend mode normalization + selection (Local vs MotherDuck)** (lines 44-61):
```ts
export type BackendMode = "auto" | "local" | "motherduck";

function normalizeBackendMode(value: string | undefined): BackendMode {
  const v = (value ?? "").trim().toLowerCase();
  if (v === "local" || v === "motherduck" || v === "auto") return v;
  return "auto";
}

function getBackendMode(): BackendMode {
  return normalizeBackendMode(process.env.NEXT_PUBLIC_BACKEND_MODE);
}

function shouldUseMotherDuck(): boolean {
  const mode = getBackendMode();
  if (mode === "local") return false;
  if (mode === "motherduck") return true;
  return Boolean(process.env.NEXT_PUBLIC_MOTHERDUCK_TOKEN);
}
```

**Token-related error messaging currently emitted in `getConnection()`** (lines 96-104):
```ts
const mode = getBackendMode();
const token = process.env.NEXT_PUBLIC_MOTHERDUCK_TOKEN;
if (!token) {
  // No MotherDuck token: callers should use the Query API fallback.
  if (mode === "motherduck") {
    throw new Error("MotherDuck token is not set but NEXT_PUBLIC_BACKEND_MODE=motherduck");
  }
  throw new Error("MotherDuck token is not set (local mode should use Query API)");
}
```

**Query API wrapper pattern (status + detail extraction)** (lines 63-83):
```ts
async function fetchQueryApi<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`/api/query${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
  });
  if (!res.ok) {
    let detail = "";
    try {
      const data = (await res.json()) as { detail?: string; error?: string };
      detail = data?.detail || data?.error || "";
    } catch {
      // ignore non-json bodies
    }
    const msg = detail ? `Query API error: ${detail}` : `Query API error (${res.status})`;
    throw new Error(msg);
  }
  return (await res.json()) as T;
}
```

**Pattern of “local path uses Query API fallback”** (example: listNotes) (lines 155-170):
```ts
export async function listNotes(limit = 50): Promise<Note[]> {
  const safeLimit = requireSafeInt("limit", limit, 1, 200);
  if (!shouldUseMotherDuck()) {
    return fetchQueryApi<Note[]>(`/notes?limit=${safeLimit}`);
  }
  // ... MotherDuck path ...
}
```

**Notes for Phase 4 planner (copy-paste intent):**
- If Phase 4 exports a mode helper for UI badge + banner suppression, it should likely be built on `getBackendMode()` + `shouldUseMotherDuck()` rather than re-deriving env logic in `page.tsx`.
- `fetchQueryApi()` already anticipates JSON error bodies using `{detail|error}`; Phase 4’s query proxy can align to this envelope for consistent UX.

---

### `web-app/app/api/query/[...path]/route.ts` (middleware/proxy, request-response)

**Analog:** `web-app/app/api/embed/route.ts` (actionable upstream failure shaping + timeout)

**Query route “raw proxy” pattern to preserve** (lines 1-35):
```ts
import { NextRequest, NextResponse } from "next/server";

const QUERY_API_URL = process.env.QUERY_API_URL || "http://localhost:8000";

function buildTargetUrl(pathParts: string[], requestUrl: URL): string {
  const base = QUERY_API_URL.replace(/\/$/, "");
  const target = new URL(`${base}/${pathParts.join("/")}`);
  target.search = requestUrl.search;
  return target.toString();
}

async function proxy(req: NextRequest, pathParts: string[]) {
  const url = new URL(req.url);
  const targetUrl = buildTargetUrl(pathParts, url);

  const headers = new Headers(req.headers);
  headers.delete("host");

  const init: RequestInit = {
    method: req.method,
    headers,
    body: req.method === "GET" || req.method === "HEAD" ? undefined : await req.text(),
    redirect: "manual",
  };

  const upstream = await fetch(targetUrl, init);
  const upstreamBody = await upstream.text();

  return new NextResponse(upstreamBody, {
    status: upstream.status,
    headers: {
      "Content-Type": upstream.headers.get("content-type") || "application/json",
    },
  });
}
```

**Embed route “actionable upstream errors + timeout” pattern to mirror** (from `web-app/app/api/embed/route.ts`):

- Timeout wiring (lines 8-22):
```ts
const controller = new AbortController();
const timer = setTimeout(() => controller.abort(), UPSTREAM_TIMEOUT_MS);
let response: Response;

try {
  response = await fetch(EMBED_API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
    signal: controller.signal,
  });
} finally {
  clearTimeout(timer);
}
```

- Actionable connectivity + timeout mapping (lines 64-91):
```ts
const message = error instanceof Error ? error.message : "Unknown error";

if (
  message.includes("ECONNREFUSED") ||
  message.includes("fetch failed") ||
  message.includes("Failed to fetch")
) {
  return NextResponse.json(
    {
      error: "Embedding server not available. For local dev run: make embed-server",
    },
    { status: 503 }
  );
}

if (message.includes("aborted")) {
  return NextResponse.json({ error: "Embedding server timeout" }, { status: 504 });
}

return NextResponse.json({ error: "Failed to generate embedding" }, { status: 500 });
```

**Notes for Phase 4 planner (copy-paste intent):**
- `/api/query/*` currently has no `try/catch`; if upstream is down, the route will throw and the client will likely see a generic failure. The embed route demonstrates the intended “return stable JSON `{error: ...}` + 503/504” behavior.
- Keep the returned JSON envelope compatible with `fetchQueryApi()` parsing `{detail|error}` so client error messages can be actionable without brittle string matching.

---

### `README.md` (docs)

**Analog:** none (content-only).

**Existing pattern to preserve:** there is a “Setup” section with `uv sync` and `.env.example` copy (lines 20-39), plus “CI checks” section (lines 82-98) that includes web app lint/typecheck commands. Any Phase 4 “compose-first web UX” quickstart should remain consistent with these commands.

---

### `web-app/README.md` (docs)

**Analog:** none (content-only).

**Existing pattern to preserve:** short sections “Setup / Development / Deployment / Architecture” (lines 5-46). Phase 4 wants this to become “local compose first” and include Local vs MotherDuck mode selection and troubleshooting; keep the structure but re-center the “Setup/Development” narrative.

## Shared Patterns

### Actionable upstream dependency failures (503/504)
**Source:** `web-app/app/api/embed/route.ts` (lines 64-91)  
**Apply to:** `web-app/app/api/query/[...path]/route.ts` (and any future upstream-proxy routes)

```ts
if (
  message.includes("ECONNREFUSED") ||
  message.includes("fetch failed") ||
  message.includes("Failed to fetch")
) {
  return NextResponse.json(
    {
      error: "Embedding server not available. For local dev run: make embed-server",
    },
    { status: 503 }
  );
}

if (message.includes("aborted")) {
  return NextResponse.json({ error: "Embedding server timeout" }, { status: 504 });
}
```

### Soft-failure classification for non-critical deps (embed-server)
**Source:** `web-app/lib/embedFailure.ts` (lines 27-51)  
**Apply to:** Semantic/Hidden flows (and any UI features where “degrade gracefully” is desired)

```ts
export function classifyEmbedFailure(err: unknown): EmbedFailure | null {
  const status = getStatusCode(err);
  if (status === 503 || status === 504) {
    return {
      kind: "embed-soft-failure",
      status,
      message:
        "Embeddings are temporarily unavailable (embed-server is starting or offline). Showing empty results for now.",
    };
  }
  // ... message-based fallback ...
  return null;
}
```

### Error envelope compatibility (`{detail|error}`)
**Source:** `web-app/lib/motherduck.ts` `fetchQueryApi()` (lines 63-83)  
**Apply to:** `/api/query/*` route responses and client-side error extraction

```ts
const data = (await res.json()) as { detail?: string; error?: string };
detail = data?.detail || data?.error || "";
const msg = detail ? `Query API error: ${detail}` : `Query API error (${res.status})`;
```

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `README.md` | docs | docs | Documentation-only change; no code analog needed |
| `web-app/README.md` | docs | docs | Documentation-only change; no code analog needed |

## Metadata

**Analog search scope:** `web-app/app/page.tsx`, `web-app/lib/*`, `web-app/app/api/*`  
**Files scanned:** 6 (`page.tsx`, `motherduck.ts`, `query route`, `embed route`, `embedFailure.ts`, `embedFailure.test.ts`)  
**Pattern extraction date:** 2026-04-27

