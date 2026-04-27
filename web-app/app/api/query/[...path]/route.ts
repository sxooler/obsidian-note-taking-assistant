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

