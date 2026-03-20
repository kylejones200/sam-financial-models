#!/usr/bin/env bash
# Run the SAM Financial Models API (UV: creates/syncs .venv and runs)
cd "$(dirname "$0")"
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 9000
