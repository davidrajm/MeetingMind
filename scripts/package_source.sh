#!/usr/bin/env bash
# Lightweight share bundle: source only, no images. The recipient's Docker
# pulls base images from Docker Hub and builds the app on first start:
#   tar xzf meetingmind-src-<date>.tar.gz && cd meetingmind
#   cp .env.example .env   # set MEETINGMIND_SECRET_KEY
#   docker compose up --build -d        # → http://localhost:3000
# Needs internet on first build (base images + python/node packages).
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p dist-share
OUT="dist-share/meetingmind-src-$(date +%Y%m%d).tar.gz"
git archive --format=tar.gz --prefix=meetingmind/ -o "$OUT" HEAD
ls -lh "$OUT"
echo "✓ share this file: $OUT"
