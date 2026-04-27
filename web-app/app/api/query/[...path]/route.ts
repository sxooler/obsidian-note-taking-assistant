import { NextRequest, NextResponse } from "next/server";

const QUERY_API_URL = process.env.QUERY_API_URL || "http://localhost:8000";
const UPSTREAM_TIMEOUT_MS = 15_000;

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
  // Do not forward browser auth context to the upstream service.
  // The Query API is selected by server-side config (`QUERY_API_URL`), not by user identity.
  headers.delete("authorization");
  headers.delete("cookie");
  headers.delete("proxy-authorization");

  const init: RequestInit = {
    method: req.method,
    headers,
    body: req.method === "GET" || req.method === "HEAD" ? undefined : await req.text(),
    redirect: "manual",
  };

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), UPSTREAM_TIMEOUT_MS);

  try {
    const upstream = await fetch(targetUrl, { ...init, signal: controller.signal });
    // Only pass through upstream bodies on success.
    // For non-2xx responses we return a stable, non-reflective JSON envelope to avoid
    // unintentionally leaking upstream error payloads to the browser.
    if (!upstream.ok) {
      // For trusted 4xx responses, attempt to surface structured validation details
      // while still masking arbitrary upstream payloads for other failures.
      if (upstream.status >= 400 && upstream.status < 500) {
        let detail: string | undefined;

        const contentType = upstream.headers.get("content-type") ?? "";
        if (contentType.toLowerCase().includes("application/json")) {
          try {
            const json = (await upstream.json()) as unknown;
            if (
              json &&
              typeof json === "object" &&
              "detail" in json &&
              typeof (json as { detail?: unknown }).detail === "string"
            ) {
              detail = (json as { detail: string }).detail;
            }
          } catch {
            // Ignore JSON parsing failures and fall back to generic error envelope.
          }
        }

        if (detail) {
          return NextResponse.json(
            {
              error: `Query API error (${upstream.status}). If you're running locally, run: docker compose up. Also verify QUERY_API_URL is set correctly for the web app.`,
              detail,
            },
            { status: upstream.status }
          );
        }
      }

      return NextResponse.json(
        {
          error: `Query API error (${upstream.status}). If you're running locally, run: docker compose up. Also verify QUERY_API_URL is set correctly for the web app.`,
        },
        { status: upstream.status }
      );
    }

    const upstreamBody = await upstream.text();

    return new NextResponse(upstreamBody, {
      status: upstream.status,
      headers: {
        "Content-Type": upstream.headers.get("content-type") || "application/json",
      },
    });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";

    if (message.includes("aborted")) {
      return NextResponse.json(
        {
          error:
            "Query API request timed out. If you're running locally, run: docker compose up. Also verify QUERY_API_URL is set correctly for the web app.",
        },
        { status: 504 }
      );
    }

    if (
      message.includes("ECONNREFUSED") ||
      message.includes("fetch failed") ||
      message.includes("Failed to fetch")
    ) {
      return NextResponse.json(
        {
          error:
            "Query API is not reachable or is misconfigured. If you're running locally, run: docker compose up. Also verify QUERY_API_URL is set correctly for the web app.",
        },
        { status: 503 }
      );
    }

    return NextResponse.json(
      {
        error:
          "Query API request failed. If you're running locally, run: docker compose up. Also verify QUERY_API_URL is set correctly for the web app.",
      },
      { status: 503 }
    );
  } finally {
    clearTimeout(timer);
  }
}

export async function GET(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  const { path } = await ctx.params;
  return proxy(req, path);
}

export async function POST(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  const { path } = await ctx.params;
  return proxy(req, path);
}

