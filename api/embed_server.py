"""Embedding server using sentence-transformers (configurable model)."""

import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Global model reference (loaded lazily)
model = None
logger = logging.getLogger("embed_server")
MAX_TEXT_CHARS = int(os.environ.get("MAX_EMBED_TEXT_CHARS", "8000"))
MAX_BODY_BYTES = int(os.environ.get("MAX_EMBED_BODY_BYTES", str(64 * 1024)))
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "BAAI/bge-m3")


def get_model():
    """Load model on first use (lazy loading)."""
    global model
    if model is None:
        logger.info("Loading embedding model: %s", EMBEDDING_MODEL)
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(EMBEDDING_MODEL)
        logger.info(
            "Model loaded: %s (dim=%s)",
            EMBEDDING_MODEL,
            getattr(model, "get_sentence_embedding_dimension", lambda: "unknown")(),
        )
    return model


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: just log, don't load model yet
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))
    logger.info("Server starting")
    yield
    # Shutdown
    logger.info("Server shutting down")


app = FastAPI(title="Embedding Server", lifespan=lifespan)

# Allow CORS from Vercel and localhost
allowed_origins = [
    "http://localhost:3000",
    "https://obsidian-rag-teal.vercel.app",
]

# Add custom origin from env if set
if os.environ.get("ALLOWED_ORIGIN"):
    allowed_origins.append(os.environ["ALLOWED_ORIGIN"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_methods=["POST", "GET", "OPTIONS"],
    allow_headers=["*"],
)


class EmbedRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_CHARS)


class EmbedResponse(BaseModel):
    embedding: list[float]


@app.post("/embed", response_model=EmbedResponse)
async def embed(request: EmbedRequest):
    """Generate embedding for input text."""
    try:
        m = get_model()  # Loads on first request
        text = request.text.strip()
        if not text:
            raise HTTPException(status_code=400, detail="Text must not be empty")
        embedding = m.encode(text).tolist()
        return EmbedResponse(embedding=embedding)
    except Exception as e:
        # Avoid leaking request bodies or env secrets via logs.
        logger.exception("Embedding error")
        if isinstance(e, HTTPException):
            raise
        raise HTTPException(status_code=500, detail="Embedding failed") from e


@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    # Fail fast on large bodies (DoS mitigation).
    content_length = request.headers.get("content-length")
    if content_length is not None:
        try:
            if int(content_length) > MAX_BODY_BYTES:
                raise HTTPException(status_code=413, detail="Request too large") from None
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid Content-Length") from None
    return await call_next(request)


@app.get("/health")
async def health():
    """Health check endpoint - returns OK immediately (model loads lazily)."""
    dim = None
    if model is not None:
        try:
            dim = int(model.get_sentence_embedding_dimension())
        except Exception:
            dim = None
    return {"status": "ok", "model": EMBEDDING_MODEL, "loaded": model is not None, "dim": dim}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "Embedding Server",
        "model": EMBEDDING_MODEL,
        "model_loaded": model is not None,
        "endpoints": ["/embed", "/health"],
    }
