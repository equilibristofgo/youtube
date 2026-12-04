#!/usr/bin/env bash
set -e

PORT="${PORT:-8088}"
WORKSPACE_DIR="${1:-/home/jose/workspace/sandbox/golang/mpc}"

echo "============================================================"
echo "🌐 Iniciando VS Code Web en http://localhost:${PORT}"
echo "📁 Workspace: ${WORKSPACE_DIR}"
echo "============================================================"

exec code serve-web \
  --port "${PORT}" \
  --host "127.0.0.1" \
  --without-connection-token \
  --accept-server-license-terms \
  --default-folder "${WORKSPACE_DIR}"

