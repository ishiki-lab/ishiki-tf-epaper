#!/usr/bin/env bash
set -euo pipefail

# Launch brickd and ishiki-tf-epaper via Docker Compose
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

COMPOSE_FILE="docker-compose.yaml"

if docker compose version >/dev/null 2>&1; then
  exec docker compose -f "${COMPOSE_FILE}" up -d "$@"
elif command -v docker-compose >/dev/null 2>&1; then
  exec docker-compose -f "${COMPOSE_FILE}" up -d "$@"
else
  echo "Error: neither 'docker compose' nor 'docker-compose' is available." >&2
  exit 1
fi
