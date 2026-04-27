// Types for our data
export interface Note {
  note_id: number;
  slug: string;
  title: string;
  content: string;
  tags: string[];
  word_count: number;
}

export interface Link {
  source_slug: string;
  target_slug: string;
  link_text: string;
}

export interface SearchResult {
  note_id: number;
  slug: string;
  title: string;
  tags: string[];
  chunk_content: string;
  similarity: number;
}

export interface Connection {
  slug: string;
  title: string;
  depth: number;
  path: string[];
}


// eslint-disable-next-line @typescript-eslint/no-explicit-any
type MDConnectionType = any;
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type MDConnectionClass = any;

// Singleton connection
let connection: MDConnectionType | null = null;
let MDConnectionCls: MDConnectionClass | null = null;
let embeddingDim: number | null = null;

export type BackendMode = "auto" | "local" | "motherduck";

export type UiBackendMode = "local" | "motherduck";

export function resolveUiBackendMode(): { mode: UiBackendMode; reason: string; isLocal: boolean } {
  const configuredMode = getBackendMode();
  const hasToken = Boolean(process.env.NEXT_PUBLIC_MOTHERDUCK_TOKEN);

  if (configuredMode === "local") {
    return { mode: "local", isLocal: true, reason: "NEXT_PUBLIC_BACKEND_MODE=local" };
  }
  if (configuredMode === "motherduck") {
    return { mode: "motherduck", isLocal: false, reason: "NEXT_PUBLIC_BACKEND_MODE=motherduck" };
  }

  if (hasToken) {
    return { mode: "motherduck", isLocal: false, reason: "NEXT_PUBLIC_BACKEND_MODE=auto+token" };
  }
  return { mode: "local", isLocal: true, reason: "NEXT_PUBLIC_BACKEND_MODE=auto+no-token" };
}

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

export class QueryApiError extends Error {
  status: number;
  detail: string;
  constructor(message: string, status: number, detail: string) {
    super(message);
    this.status = status;
    this.detail = detail;
  }
}

export function classifyQueryApiFailure(err: unknown): { actionable: boolean; message: string } | null {
  const message = err instanceof Error ? err.message : "";

  if (err instanceof QueryApiError && (err.status === 503 || err.status === 504)) {
    return { actionable: true, message: err.detail || message };
  }

  // Fallback: detect the proxy's actionable copy when status isn't available.
  const proxyHint =
    message.includes("QUERY_API_URL") || message.includes("docker compose up") || message.includes("Query API");
  if (proxyHint && (message.includes("503") || message.includes("504") || message.includes("not reachable") || message.includes("misconfigured"))) {
    return { actionable: true, message };
  }

  return null;
}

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
    throw new QueryApiError(msg, res.status, detail);
  }
  return (await res.json()) as T;
}

async function getMDConnection(): Promise<MDConnectionClass> {
  if (!MDConnectionCls) {
    const wasmModule = await import("@motherduck/wasm-client");
    MDConnectionCls = wasmModule.MDConnection;
  }
  return MDConnectionCls;
}

export async function getConnection(): Promise<MDConnectionType> {
  if (connection) return connection;

  const mode = getBackendMode();
  const token = process.env.NEXT_PUBLIC_MOTHERDUCK_TOKEN;
  if (!token) {
    // No MotherDuck token: callers should use the Query API fallback.
    if (mode === "motherduck") {
      throw new Error("NEXT_PUBLIC_BACKEND_MODE=motherduck requires NEXT_PUBLIC_MOTHERDUCK_TOKEN");
    }
    throw new Error("MotherDuck is not enabled; use local mode or configure MotherDuck");
  }

  const MD = await getMDConnection();
  connection = await MD.create({
    mdToken: token,
  });

  // Use the obsidian_rag database
  await connection.evaluateQuery("USE obsidian_rag;");

  return connection;
}

async function getEmbeddingDim(): Promise<number> {
  if (embeddingDim) return embeddingDim;

  const conn = await getConnection();

  // Preferred: explicit dimension stored in metadata
  try {
    const result = await conn.evaluateQuery(
      "SELECT value FROM metadata WHERE key = 'embedding_dim' LIMIT 1;"
    );
    const rows = result.data.toRows() as unknown as Array<{ value?: string }>;
    const value = rows?.[0]?.value;
    const parsed = value ? Number.parseInt(value, 10) : NaN;
    if (Number.isFinite(parsed) && parsed > 0) {
      embeddingDim = parsed;
      return embeddingDim;
    }
  } catch {
    // fall through
  }

  // Legacy DBs may not have metadata.embedding_dim; infer from existing embeddings.
  try {
    const result = await conn.evaluateQuery(
      "SELECT len(embedding) AS dim FROM embeddings LIMIT 1;"
    );
    const rows = result.data.toRows() as unknown as Array<{ dim?: number }>;
    const dim = rows?.[0]?.dim;
    if (typeof dim === "number" && Number.isFinite(dim) && dim > 0) {
      embeddingDim = dim;
      return embeddingDim;
    }
  } catch {
    // fall through
  }

  throw new Error(
    "Embedding dimension not found. This database is missing metadata.embedding_dim and has no embeddings to infer from. " +
      "Please re-ingest (or re-run ingestion on an existing DB) to populate metadata."
  );
}

function escapeSqlLiteral(value: string): string {
  return value.replace(/'/g, "''");
}

function requireSafeInt(name: string, value: number, min: number, max: number): number {
  if (!Number.isSafeInteger(value) || value < min || value > max) {
    throw new Error(`${name} must be an integer in [${min}, ${max}]`);
  }
  return value;
}

function validateEmbeddingVector(vec: number[], dim: number): void {
  if (!Array.isArray(vec) || vec.length !== dim) {
    throw new Error(`Embedding length mismatch: expected ${dim}, got ${vec?.length ?? "unknown"}`);
  }
  // Minimal sanity check: avoid NaN/Infinity silently poisoning similarity math
  for (let i = 0; i < vec.length; i++) {
    const v = vec[i];
    if (typeof v !== "number" || !Number.isFinite(v)) {
      throw new Error(`Invalid embedding value at index ${i}`);
    }
  }
}

// List all notes
export async function listNotes(limit = 50): Promise<Note[]> {
  const safeLimit = requireSafeInt("limit", limit, 1, 200);
  if (!shouldUseMotherDuck()) {
    return fetchQueryApi<Note[]>(`/notes?limit=${safeLimit}`);
  }

  const conn = await getConnection();
  const result = await conn.evaluateQuery(`
      SELECT note_id, slug, title, content, tags, word_count
      FROM notes
      ORDER BY title
      LIMIT ${safeLimit}
    `);
  return result.data.toRows() as unknown as Note[];
}

// Search notes by title
export async function searchNotesByTitle(query: string): Promise<Note[]> {
  if (!shouldUseMotherDuck()) {
    const q = encodeURIComponent(query);
    return fetchQueryApi<Note[]>(`/notes/search?query=${q}`);
  }

  const conn = await getConnection();
  const escapedQuery = escapeSqlLiteral(query);
  const result = await conn.evaluateQuery(`
      SELECT note_id, slug, title, content, tags, word_count
      FROM notes
      WHERE title ILIKE '%${escapedQuery}%' OR slug ILIKE '%${escapedQuery}%'
      ORDER BY title
      LIMIT 20
    `);
  return result.data.toRows() as unknown as Note[];
}

// Get backlinks (notes that link TO a given note)
export async function getBacklinks(slug: string): Promise<Note[]> {
  if (!shouldUseMotherDuck()) {
    return fetchQueryApi<Note[]>(`/notes/${encodeURIComponent(slug)}/backlinks`);
  }

  const conn = await getConnection();
  const escapedSlug = escapeSqlLiteral(slug);
  const result = await conn.evaluateQuery(`
      SELECT DISTINCT n.note_id, n.slug, n.title, n.content, n.tags, n.word_count
      FROM links l
      JOIN notes n ON l.source_slug = n.slug
      WHERE l.target_slug = '${escapedSlug}'
      ORDER BY n.title
    `);
  return result.data.toRows() as unknown as Note[];
}

// Get forward links (notes that a given note links TO)
export async function getForwardLinks(slug: string): Promise<Note[]> {
  if (!shouldUseMotherDuck()) {
    return fetchQueryApi<Note[]>(`/notes/${encodeURIComponent(slug)}/forward-links`);
  }

  const conn = await getConnection();
  const escapedSlug = escapeSqlLiteral(slug);
  const result = await conn.evaluateQuery(`
      SELECT DISTINCT n.note_id, n.slug, n.title, n.content, n.tags, n.word_count
      FROM links l
      JOIN notes n ON l.target_slug = n.slug
      WHERE l.source_slug = '${escapedSlug}'
      ORDER BY n.title
    `);
  return result.data.toRows() as unknown as Note[];
}

// Get connections via graph traversal (N hops)
export async function getConnections(
  slug: string,
  hops = 2
): Promise<Connection[]> {
  const safeHops = requireSafeInt("hops", hops, 1, 3);
  if (!shouldUseMotherDuck()) {
    return fetchQueryApi<Connection[]>(
      `/notes/${encodeURIComponent(slug)}/connections?hops=${safeHops}`
    );
  }

  const conn = await getConnection();
  const escapedSlug = escapeSqlLiteral(slug);

  const result = await conn.evaluateQuery(`
    WITH RECURSIVE connections AS (
      -- Base case: direct links from start note
      SELECT
        CASE WHEN l.source_slug = '${escapedSlug}' THEN l.target_slug ELSE l.source_slug END as slug,
        1 as depth,
        ['${escapedSlug}', CASE WHEN l.source_slug = '${escapedSlug}' THEN l.target_slug ELSE l.source_slug END] as path
      FROM links l
      WHERE l.source_slug = '${escapedSlug}' OR l.target_slug = '${escapedSlug}'

      UNION

      -- Recursive case: follow links from connected notes
      SELECT
        CASE WHEN l.source_slug = c.slug THEN l.target_slug ELSE l.source_slug END as slug,
        c.depth + 1 as depth,
        list_append(c.path, CASE WHEN l.source_slug = c.slug THEN l.target_slug ELSE l.source_slug END) as path
      FROM connections c
      JOIN links l ON (l.source_slug = c.slug OR l.target_slug = c.slug)
      WHERE c.depth < ${safeHops}
        AND NOT list_contains(c.path, CASE WHEN l.source_slug = c.slug THEN l.target_slug ELSE l.source_slug END)
    )
    SELECT DISTINCT ON (c.slug)
      c.slug,
      n.title,
      c.depth,
      c.path
    FROM connections c
    JOIN notes n ON c.slug = n.slug
    WHERE c.slug != '${escapedSlug}'
    ORDER BY c.slug, c.depth
    LIMIT 50
  `);

  return result.data.toRows() as unknown as Connection[];
}

// Get notes sharing tags via hyperedges
export async function getSharedTags(
  slug: string,
  minShared = 2
): Promise<{ slug: string; title: string; shared_tags: string[] }[]> {
  const safeMinShared = requireSafeInt("minShared", minShared, 1, 10);
  if (!shouldUseMotherDuck()) {
    return fetchQueryApi<{ slug: string; title: string; shared_tags: string[] }[]>(
      `/notes/${encodeURIComponent(slug)}/shared-tags?min_shared=${safeMinShared}`
    );
  }

  const conn = await getConnection();
  const escapedSlug = escapeSqlLiteral(slug);

  const result = await conn.evaluateQuery(`
    WITH target_tags AS (
      SELECT hm.hyperedge_id, h.edge_value as tag
      FROM hyperedge_members hm
      JOIN hyperedges h ON hm.hyperedge_id = h.hyperedge_id
      JOIN notes n ON hm.note_id = n.note_id
      WHERE n.slug = '${escapedSlug}' AND h.edge_type = 'tag'
    ),
    shared AS (
      SELECT
        n2.slug,
        n2.title,
        list(DISTINCT tt.tag ORDER BY tt.tag) as shared_tags
      FROM target_tags tt
      JOIN hyperedge_members hm2 ON tt.hyperedge_id = hm2.hyperedge_id
      JOIN notes n2 ON hm2.note_id = n2.note_id
      WHERE n2.slug != '${escapedSlug}'
      GROUP BY n2.slug, n2.title
      HAVING COUNT(DISTINCT tt.tag) >= ${safeMinShared}
    )
    SELECT * FROM shared
    ORDER BY len(shared_tags) DESC, title
    LIMIT 20
  `);

  return result.data.toRows() as unknown as {
    slug: string;
    title: string;
    shared_tags: string[];
  }[];
}

// Semantic search using manual cosine similarity
export async function semanticSearch(
  queryEmbedding: number[],
  limit = 10
): Promise<SearchResult[]> {
  const safeLimit = requireSafeInt("limit", limit, 1, 200);

  if (!shouldUseMotherDuck()) {
    // Query API derives embedding dim from the DB metadata; don't pre-validate client-side.
    const results = await fetchQueryApi<
      Array<Omit<SearchResult, "tags"> & { tags?: string[] | null }>
    >("/search/semantic", {
      method: "POST",
      body: JSON.stringify({ embedding: queryEmbedding, limit: safeLimit }),
    });
    return results.map((r) => ({ ...r, tags: Array.isArray(r.tags) ? r.tags : [] }));
  }

  const conn = await getConnection();
  const dim = await getEmbeddingDim();
  validateEmbeddingVector(queryEmbedding, dim);
  const embeddingStr = `[${queryEmbedding.join(",")}]::FLOAT[${dim}]`;

  const result = await conn.evaluateQuery(`
    WITH query_vec AS (
      SELECT ${embeddingStr} as qvec
    ),
    similarities AS (
      SELECT
        c.chunk_id,
        c.note_id,
        c.content as chunk_content,
        -- Manual cosine similarity
        list_dot_product(e.embedding, q.qvec) /
        (sqrt(list_sum(list_transform(e.embedding, x -> x*x))) *
         sqrt(list_sum(list_transform(q.qvec, x -> x*x)))) as similarity
      FROM chunks c
      JOIN embeddings e ON c.chunk_id = e.chunk_id
      CROSS JOIN query_vec q
    )
    SELECT
      s.note_id,
      n.slug,
      n.title,
      s.chunk_content,
      s.similarity
    FROM similarities s
    JOIN notes n ON s.note_id = n.note_id
    ORDER BY s.similarity DESC
    LIMIT ${safeLimit}
  `);

  return result.data.toRows() as unknown as SearchResult[];
}

// Find hidden connections (semantically similar but not linked)
export async function findHiddenConnections(
  slug: string,
  queryEmbedding: number[],
  limit = 10
): Promise<SearchResult[]> {
  const safeLimit = requireSafeInt("limit", limit, 1, 200);
  if (!shouldUseMotherDuck()) {
    const results = await fetchQueryApi<
      Array<Omit<SearchResult, "tags"> & { tags?: string[] | null }>
    >("/search/hidden", {
      method: "POST",
      body: JSON.stringify({ slug, embedding: queryEmbedding, limit: safeLimit }),
    });
    return results.map((r) => ({ ...r, tags: Array.isArray(r.tags) ? r.tags : [] }));
  }

  const conn = await getConnection();
  const escapedSlug = escapeSqlLiteral(slug);
  const dim = await getEmbeddingDim();
  validateEmbeddingVector(queryEmbedding, dim);
  const embeddingStr = `[${queryEmbedding.join(",")}]::FLOAT[${dim}]`;

  const result = await conn.evaluateQuery(`
    WITH query_vec AS (
      SELECT ${embeddingStr} as qvec
    ),
    linked_notes AS (
      SELECT DISTINCT target_slug as slug FROM links WHERE source_slug = '${escapedSlug}'
      UNION
      SELECT DISTINCT source_slug as slug FROM links WHERE target_slug = '${escapedSlug}'
    ),
    similarities AS (
      SELECT
        c.chunk_id,
        c.note_id,
        c.content as chunk_content,
        list_dot_product(e.embedding, q.qvec) /
        (sqrt(list_sum(list_transform(e.embedding, x -> x*x))) *
         sqrt(list_sum(list_transform(q.qvec, x -> x*x)))) as similarity
      FROM chunks c
      JOIN embeddings e ON c.chunk_id = e.chunk_id
      JOIN notes n ON c.note_id = n.note_id
      CROSS JOIN query_vec q
      WHERE n.slug != '${escapedSlug}'
        AND n.slug NOT IN (SELECT slug FROM linked_notes)
    )
    SELECT
      s.note_id,
      n.slug,
      n.title,
      s.chunk_content,
      s.similarity
    FROM similarities s
    JOIN notes n ON s.note_id = n.note_id
    ORDER BY s.similarity DESC
    LIMIT ${safeLimit}
  `);

  return result.data.toRows() as unknown as SearchResult[];
}
