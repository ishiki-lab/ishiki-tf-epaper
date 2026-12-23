#!/usr/bin/env bash
set -euo pipefail

# ishiki-tf-epaper Podman multi-arch build script
# Note: python:3.11-slim-bookworm does not publish a linux/arm/v6 image.
# Building linux/arm/v7 on Apple Silicon requires qemu-arm binfmt_misc in the Podman VM:
#   podman run --privileged --rm docker.io/tonistiigi/binfmt --install arm
IMAGE="docker.io/ishikilab/ishiki-tf-epaper:0.0.1"
# PLATFORMS="linux/amd64,linux/arm64,linux/arm/v7"
PLATFORMS="linux/arm64,linux/amd64"

# Recreate manifest cleanly
podman manifest rm "${IMAGE}" 2>/dev/null || true
podman manifest create "${IMAGE}"

# Build for each target platform and add to the manifest
podman build \
  --platform="${PLATFORMS}" \
  --manifest "${IMAGE}" \
  -f Containerfile \
  .

# Push the multi-arch manifest and images to the registry
podman manifest push --all "${IMAGE}" "docker://${IMAGE}"
