FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Default port (Railway overrides via PORT env)
ENV PORT=8080

# Allow choosing the model at build-time (for pre-download) and at runtime (via env).
ARG EMBEDDING_MODEL="BAAI/bge-m3"
ENV EMBEDDING_MODEL="${EMBEDDING_MODEL}"

# Pre-download the model during build (faster cold starts)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('${EMBEDDING_MODEL}')"

# Copy application
COPY embed_server.py .

# Use shell form with explicit bash to expand variables
CMD ["/bin/sh", "-c", "uvicorn embed_server:app --host 0.0.0.0 --port ${PORT}"]
