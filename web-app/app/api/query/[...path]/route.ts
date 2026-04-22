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

export async function GET(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  const { path } = await ctx.params;
  return proxy(req, path);
}

export async function POST(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  const { path } = await ctx.params;
  return proxy(req, path);
}

