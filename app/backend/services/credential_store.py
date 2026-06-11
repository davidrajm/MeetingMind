"""Encrypted credential store (Module 5).

Secrets live in config/.secrets.enc, encrypted with Fernet (AES-CBC + HMAC).
The Fernet key is derived from MEETINGMIND_SECRET_KEY via PBKDF2-HMAC-SHA256
with a per-installation random salt stored alongside the ciphertext.

Resolution order on read: MEETINGMIND_<NAME> env var > encrypted store > None.
"""
import base64
import json
import os
from typing import Dict, List, Optional

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from core import paths
from core.logging import get_logger, log_event

log = get_logger("credentials")

_PBKDF2_ITERATIONS = 600_000

# Canonical secret names used across the app
LLM_API_KEY = "LLM_API_KEY"
EMBEDDING_API_KEY = "EMBEDDING_API_KEY"
RERANKER_API_KEY = "RERANKER_API_KEY"
OCR_API_KEY = "OCR_API_KEY"


class MasterKeyMissing(RuntimeError):
    pass


def _master_password() -> str:
    key = os.environ.get("MEETINGMIND_SECRET_KEY", "").strip()
    if not key or key == "change-me":
        raise MasterKeyMissing(
            "MEETINGMIND_SECRET_KEY is not set. Set it in .env (see .env.example) "
            "and BACK IT UP — without it stored credentials cannot be decrypted."
        )
    return key


def _fernet(salt: bytes) -> Fernet:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt,
                     iterations=_PBKDF2_ITERATIONS)
    return Fernet(base64.urlsafe_b64encode(kdf.derive(_master_password().encode())))


def _load_raw() -> Dict:
    if not paths.SECRETS_FILE.exists():
        return {"salt": base64.b64encode(os.urandom(16)).decode(), "data": None}
    return json.loads(paths.SECRETS_FILE.read_text())


def _load_secrets() -> tuple[Dict[str, str], bytes]:
    raw = _load_raw()
    salt = base64.b64decode(raw["salt"])
    if raw["data"] is None:
        return {}, salt
    try:
        plaintext = _fernet(salt).decrypt(raw["data"].encode())
    except InvalidToken:
        # MEETINGMIND_SECRET_KEY changed since the store was written. PRD
        # recovery path: treat the store as lost; user re-enters credentials.
        log_event(log, "secrets_unreadable_wrong_master_key",
                  detail="Existing .secrets.enc cannot be decrypted with the "
                         "current MEETINGMIND_SECRET_KEY; re-enter credentials "
                         "in Settings to rebuild it.", level=30)
        return {}, salt
    return json.loads(plaintext), salt


def _save_secrets(secrets: Dict[str, str], salt: bytes) -> None:
    token = _fernet(salt).encrypt(json.dumps(secrets).encode()).decode()
    payload = json.dumps({"salt": base64.b64encode(salt).decode(), "data": token})
    paths.SECRETS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = paths.SECRETS_FILE.with_suffix(".enc.tmp")
    tmp.write_text(payload)
    os.chmod(tmp, 0o600)
    tmp.replace(paths.SECRETS_FILE)


def set_secret(name: str, value: str) -> None:
    secrets, salt = _load_secrets()
    secrets[name] = value
    _save_secrets(secrets, salt)
    log_event(log, "secret_updated", name=name)


def delete_secret(name: str) -> None:
    secrets, salt = _load_secrets()
    if secrets.pop(name, None) is not None:
        _save_secrets(secrets, salt)
        log_event(log, "secret_deleted", name=name)


def get_secret(name: str) -> Optional[str]:
    env_val = os.environ.get(f"MEETINGMIND_{name}")
    if env_val:
        return env_val
    try:
        secrets, _ = _load_secrets()
    except MasterKeyMissing:
        return None
    return secrets.get(name)


def list_secret_names() -> List[str]:
    names = set()
    try:
        secrets, _ = _load_secrets()
        names.update(k for k, v in secrets.items() if v)
    except MasterKeyMissing:
        pass
    names.update(k.removeprefix("MEETINGMIND_") for k in os.environ
                 if k.startswith("MEETINGMIND_") and k.endswith("_API_KEY"))
    return sorted(names)
