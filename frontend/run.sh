#!/usr/bin/env bash
# Start the React + Vite clinician UI (proxies API to FastAPI on :8000).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

if [[ ! -d node_modules ]]; then
  npm install
fi

echo "Starting Awuku CDSS UI on http://127.0.0.1:5173"
echo "Make sure the backend is running: ../backend/run.sh"
npm run dev -- --host 127.0.0.1 --port 5173
