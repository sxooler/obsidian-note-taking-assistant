import { NextRequest, NextResponse } from "next/server";

// Embedding server URL - local dev or Railway deployment
const EMBED_API_URL = process.env.EMBED_API_URL || "http://localhost:8001/embed";
const MAX_TEXT_CHARS = 8_000;
const UPSTREAM_TIMEOUT_MS = 20_000;

async function getEmbedding(text: string): Promise<number[]> {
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

  if (!response.ok) {
    throw new Error(`Embedding server error: ${response.status}`);
  }

  const data = await response.json();
  return data.embedding;
}

export async function POST(request: NextRequest) {
  try {
    let body: unknown;
    try {
      body = await request.json();
    } catch {
      return NextResponse.json({ error: "Invalid JSON payload" }, { status: 400 });
    }

    const text = (body as { text?: unknown } | null | undefined)?.text;

    if (typeof text !== "string") {
      return NextResponse.json(
        { error: "Text is required and must be a string" },
        { status: 400 }
      );
    }

    const normalized = text.trim();
    if (!normalized) {
      return NextResponse.json({ error: "Text must not be empty" }, { status: 400 });
    }
    if (normalized.length > MAX_TEXT_CHARS) {
      return NextResponse.json(
        { error: `Text too long (max ${MAX_TEXT_CHARS} chars)` },
        { status: 413 }
      );
    }

    const embedding = await getEmbedding(text);
    return NextResponse.json({ embedding });

  } catch (error) {
    // Do not log request bodies or secrets. Keep logs minimal.
    console.error("Embedding error");

    const message = error instanceof Error ? error.message : "Unknown error";

    // Check if it's a connection error (server not running)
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

    return NextResponse.json(
      { error: "Failed to generate embedding" },
      { status: 500 }
    );
  }
}
