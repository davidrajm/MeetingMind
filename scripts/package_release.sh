#!/usr/bin/env bash
# Package MeetingMind for sharing: docker images + compose file + env template.
# Output: dist-share/meetingmind-<date>.tar.gz  (load on any machine with Docker)
set -euo pipefail
cd "$(dirname "$0")/.."

STAMP=$(date +%Y%m%d)
OUT="dist-share"
PKG="$OUT/meetingmind-$STAMP"
mkdir -p "$PKG"

echo "→ saving images (this is several GB, be patient)…"
docker save meetingmind-backend meetingmind-frontend meetingmind-worker \
    chromadb/chroma -o "$PKG/meetingmind-images.tar"

echo "→ bundling compose + docs…"
cp docker-compose.yml docker-compose.prod.yml .env.example "$PKG/"
cat > "$PKG/README-FIRST.md" <<'EOF'
# MeetingMind RAG — shared image bundle

Requirements: Docker Desktop (or Docker Engine + Compose v2).

```bash
docker load -i meetingmind-images.tar      # one-time import (~few minutes)
cp .env.example .env                       # then EDIT .env:
#   set MEETINGMIND_SECRET_KEY to any long random string — and back it up
docker compose up -d
```

Open http://localhost:3000 — create a Knowledge Folder, upload .docx/.pdf/.pptx
meeting minutes, then ask questions in Chat.

Notes
- First indexing run downloads the embedding models (~200 MB) once.
- Works fully offline/extractive out of the box. For AI-synthesised answers,
  add an LLM API key in Settings → LLM (Anthropic, OpenAI, Kimchi, Ollama…).
- All data stays in local Docker volumes on your machine.
EOF

# dev override would bind-mount source that the friend doesn't have
echo "→ compressing…"
tar czf "$OUT/meetingmind-$STAMP.tar.gz" -C "$OUT" "meetingmind-$STAMP"
rm -rf "$PKG"
ls -lh "$OUT/meetingmind-$STAMP.tar.gz"
echo "✓ share this file: $OUT/meetingmind-$STAMP.tar.gz"
