# Second Brain RAG — Web App

Browser-based UI for browsing notes, semantic search, and hidden connections.

## Local (recommended)

The simplest way to run the full stack locally is Docker Compose from the repo root:

```bash
docker compose up
```

This starts:
- **web app** on `http://localhost:3000`
- **query-api** (the backend the UI calls, via `QUERY_API_URL`)
- **embed-server** (for semantic features, via `EMBED_API_URL`)

## Mode selection

The web app can run against either a **local backend** (`query-api`) or **MotherDuck**.

### `NEXT_PUBLIC_BACKEND_MODE`

Supported values: `auto | local | motherduck`

- **`local`**: force local backend (no MotherDuck token required)
- **`motherduck`**: force MotherDuck (requires a token)
- **`auto`** (default): use MotherDuck **only** when `NEXT_PUBLIC_MOTHERDUCK_TOKEN` is set; otherwise fall back to local

### Example configurations

Local-only (recommended for development):

```bash
NEXT_PUBLIC_BACKEND_MODE=local
QUERY_API_URL=http://localhost:8000
EMBED_API_URL=http://localhost:8001/embed
```

Auto mode (local by default, MotherDuck only when token is present):

```bash
NEXT_PUBLIC_BACKEND_MODE=auto
# Optional: if set, enables MotherDuck in auto mode
NEXT_PUBLIC_MOTHERDUCK_TOKEN=YOUR_TOKEN_HERE
```

`NEXT_PUBLIC_MOTHERDUCK_TOKEN` is a **secret**. Do not commit it, and do not paste real tokens into issues/screenshots.

## Troubleshooting

### Query API is down or misconfigured (`QUERY_API_URL`)

**Symptoms**
- Browse tab shows errors or an empty list
- Requests fail with connection errors / 503 / 504

**Fix**
- Ensure the stack is running:

```bash
docker compose up
```

- Verify your `QUERY_API_URL` points to the backend:
  - local compose default is `http://localhost:8000`
- If you changed ports or run services outside compose, update `QUERY_API_URL` accordingly.

## Environment variables

| Variable | Required | Description |
|---|---:|---|
| `NEXT_PUBLIC_BACKEND_MODE` | no | Backend selection: `auto|local|motherduck` |
| `NEXT_PUBLIC_MOTHERDUCK_TOKEN` | only for MotherDuck | MotherDuck token (secret); enables MotherDuck in `auto` mode |
| `QUERY_API_URL` | for local backend | Base URL for the Query API (e.g. `http://localhost:8000`) |
| `EMBED_API_URL` | for semantic features | Embed server URL (e.g. `http://localhost:8001/embed`) |

## Deployment (optional)

- **Frontend**: deploy to Vercel and set the env vars above in project settings.
- **Embedding Server**: deploy `/api` (FastAPI) somewhere reachable and set `EMBED_API_URL`.
- **Query API**: deploy `/query-api` somewhere reachable and set `QUERY_API_URL`.
