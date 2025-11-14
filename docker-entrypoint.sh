#!/bin/bash
set -e

echo "Running database migrations..."
uv run alembic upgrade head

echo "Checking if database needs seeding..."
uv run python scripts/seed_database.py

echo "Starting FastAPI application..."
exec uv run uvicorn src.main:app --host 0.0.0.0 --port 8000
