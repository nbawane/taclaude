#!/usr/bin/env bash
# Restart the Streamlit dashboard: stop whatever listens on the port, start it again in the background, wait until
# it answers. Usage: scripts/restart_app.sh [port]   (default 8501). Log: reports/streamlit.log
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${1:-8501}"
LOG="$ROOT/reports/streamlit.log"
mkdir -p "$ROOT/reports"

pids="$(lsof -ti tcp:"$PORT" -sTCP:LISTEN 2>/dev/null || true)"
if [ -n "$pids" ]; then
  echo "stopping $pids on port $PORT"
  kill $pids 2>/dev/null || true
  for _ in $(seq 1 20); do lsof -ti tcp:"$PORT" -sTCP:LISTEN >/dev/null 2>&1 || break; sleep 0.5; done
  pids="$(lsof -ti tcp:"$PORT" -sTCP:LISTEN 2>/dev/null || true)"
  [ -n "$pids" ] && kill -9 $pids 2>/dev/null || true
fi

cd "$ROOT"
nohup .venv/bin/streamlit run app.py --server.address localhost --server.port "$PORT" --server.headless true \
  --browser.gatherUsageStats false >"$LOG" 2>&1 &
disown || true

for _ in $(seq 1 40); do
  if [ "$(curl -s -o /dev/null -w '%{http_code}' "http://localhost:$PORT/_stcore/health")" = "200" ]; then
    echo "dashboard up: http://localhost:$PORT (log: $LOG)"
    exit 0
  fi
  sleep 0.5
done
echo "dashboard did not answer on port $PORT; see $LOG" >&2
exit 1
