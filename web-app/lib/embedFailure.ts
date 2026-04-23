export type EmbedFailureKind = "embed-soft-failure";

export type EmbedFailure = {
  kind: EmbedFailureKind;
  message: string;
  status?: number;
};

function getStatusCode(err: unknown): number | undefined {
  if (!err || typeof err !== "object") return undefined;
  const maybe = err as { status?: unknown; statusCode?: unknown };
  const status =
    typeof maybe.status === "number"
      ? maybe.status
      : typeof maybe.statusCode === "number"
        ? maybe.statusCode
        : undefined;
  return Number.isFinite(status) ? status : undefined;
}

function getMessage(err: unknown): string {
  if (err instanceof Error && typeof err.message === "string") return err.message;
  if (typeof err === "string") return err;
  return "";
}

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

  const msg = getMessage(err).toLowerCase();
  if (
    msg.includes("embedding server not available") ||
    msg.includes("embedding server timeout")
  ) {
    return {
      kind: "embed-soft-failure",
      message:
        "Embeddings are temporarily unavailable (embed-server is starting or offline). Showing empty results for now.",
    };
  }

  return null;
}

