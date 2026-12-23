#!/usr/bin/env bash
set -euo pipefail

# Launch brickd and ishiki-tf-epaper via Podman Compose on Raspberry Pi Zero
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

COMPOSE_FILE="podman-compose.yaml"

if command -v podman-compose >/dev/null 2>&1; then
  exec podman-compose -f "${COMPOSE_FILE}" up -d "$@"
elif podman compose version >/dev/null 2>&1; then
  exec podman compose -f "${COMPOSE_FILE}" up -d "$@"
else
  echo "Error: neither 'podman-compose' nor 'podman compose' is available." >&2
  exit 1
fi
