# Operations Guide

## Volumes & what they hold

| Volume | Contents | Loss impact |
|---|---|---|
| `raw-data` | Original uploaded/dropped source files + `registry.json` | Source of truth — back up |
| `processed` | Converted markdown, metadata sidecars, generated reports | Rebuildable from raw-data (`python ingest.py batch` after clearing registry) |
| `vector-store` | ChromaDB index | Rebuildable (`POST /api/settings/rebuild-index`) |
| `config` | `settings.yaml`, `folders.json`, `.secrets.enc` | Folders/settings/credentials — back up |
| `model-cache` | Downloaded HF models (~200 MB) | Re-downloaded automatically |

## Backup

```bash
docker compose stop
for v in raw-data processed config; do
  docker run --rm -v meetingmind_$v:/v -v "$PWD/backup":/b alpine \
    tar czf /b/$v.tgz -C /v .
done
docker compose start
```

Restore by extracting the tarballs into the volumes the same way (`tar xzf`).

## Secret key

`MEETINGMIND_SECRET_KEY` encrypts `.secrets.enc`. **Back it up** (password
manager). If lost: the app keeps running, but stored API keys become
unreadable — a warning (`secrets_unreadable_wrong_master_key`) is logged and
all credentials must be re-entered in Settings, which rewrites the store.

## Common tasks

```bash
docker compose logs -f worker            # watch ingestion
docker compose exec backend python ingest.py batch   # force re-scan
curl -s localhost:8000/api/health        # index stats
```

## No secrets in images

Images contain no credentials; everything arrives via `.env` /
environment / the encrypted config volume. Verify with:
`docker history meetingmind-backend | grep -i key` (expect nothing).
