"""Central path registry. All data locations resolve through here so the same
code runs locally (./data-local) and in Docker (/data) by setting MEETINGMIND_DATA_DIR."""
import os
from pathlib import Path

# locally this file lives at <repo>/app/backend/core/paths.py (parents[3] =
# repo root); in the Docker image it's /app/core/paths.py, where that ancestor
# doesn't exist — fall back to the filesystem root (env vars supply all paths).
_here = Path(__file__).resolve()
REPO_ROOT = _here.parents[3] if len(_here.parents) > 3 else Path("/")

DATA_DIR = Path(os.environ.get("MEETINGMIND_DATA_DIR", REPO_ROOT / "data-local"))
CONFIG_DIR = Path(os.environ.get("MEETINGMIND_CONFIG_DIR", REPO_ROOT / "config"))

RAW_DATA_DIR = DATA_DIR / "raw-data"
PROCESSED_DIR = DATA_DIR / "processed"
MARKDOWN_DIR = PROCESSED_DIR / "markdown"
METADATA_DIR = PROCESSED_DIR / "metadata"
REPORTS_DIR = PROCESSED_DIR / "reports"
VECTOR_STORE_DIR = DATA_DIR / "vector-store"
LOGS_DIR = DATA_DIR / "logs"

REGISTRY_FILE = RAW_DATA_DIR / "registry.json"
FOLDERS_FILE = CONFIG_DIR / "folders.json"
SETTINGS_FILE = CONFIG_DIR / "settings.yaml"
SECRETS_FILE = CONFIG_DIR / ".secrets.enc"

# Default settings shipped with the repo; used to seed SETTINGS_FILE when the
# config dir is an empty Docker volume.
DEFAULT_SETTINGS_FILE = REPO_ROOT / "config" / "settings.yaml"


def ensure_dirs() -> None:
    for d in (RAW_DATA_DIR, MARKDOWN_DIR, METADATA_DIR, REPORTS_DIR,
              VECTOR_STORE_DIR, LOGS_DIR, CONFIG_DIR):
        d.mkdir(parents=True, exist_ok=True)
