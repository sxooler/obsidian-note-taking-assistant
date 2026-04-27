FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY query_api ./query_api

ENV PORT=8000
ENV DB_PATH=/data/second_brain.duckdb

CMD ["/bin/sh", "-c", "uvicorn query_api.main:app --host 0.0.0.0 --port ${PORT}"]

