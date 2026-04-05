import hashlib
import hmac
import secrets
import string
import base64
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any

from cryptography.fernet import Fernet
from passlib.context import CryptContext

from app.config import settings
from app.core.constants import ALL_TASK_TYPES, DANGEROUS_TASK_TYPES

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
fernet = Fernet(settings.script_encryption_key.encode())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def generate_agent_token() -> str:
    return secrets.token_urlsafe(32)


def generate_invite_code(length: int = 16) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def verify_password(plain_password: str, password_hash: str) -> bool:
    if password_hash.startswith("pbkdf2_sha256$"):
        _, iterations_raw, salt_raw, expected = password_hash.split("$", 3)
        iterations = int(iterations_raw)
        salt = base64.urlsafe_b64decode(salt_raw.encode("utf-8"))
        actual = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt, iterations).hex()
        return hmac.compare_digest(actual, expected)

    if password_hash.startswith("sha256$"):
        expected = password_hash.split("$", 1)[1]
        actual = hashlib.sha256(plain_password.encode("utf-8")).hexdigest()
        return hmac.compare_digest(actual, expected)
    return pwd_context.verify(plain_password, password_hash)


def ensure_supported_task_type(task_type: str) -> None:
    if task_type not in ALL_TASK_TYPES:
        raise ValueError(f"Unsupported task type: {task_type}")


def is_dangerous_task_type(task_type: str) -> bool:
    ensure_supported_task_type(task_type)
    return task_type in DANGEROUS_TASK_TYPES


def checksum_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def prepare_params_for_storage(task_type: str, params_json: dict[str, Any] | None) -> dict[str, Any]:
    ensure_supported_task_type(task_type)
    prepared = deepcopy(params_json or {})

    if task_type == "run_script":
        prepared.pop("script_encrypted", None)
        prepared.pop("script_checksum", None)

        script = prepared.pop("script", None)
        if not isinstance(script, str) or not script.strip():
            raise ValueError("run_script requires a non-empty script field")

        prepared["script_encrypted"] = fernet.encrypt(script.encode("utf-8")).decode("utf-8")
        prepared["script_checksum"] = checksum_text(script)

    return prepared


def restore_params_for_delivery(task_type: str, params_json: dict[str, Any] | None) -> dict[str, Any]:
    ensure_supported_task_type(task_type)
    restored = deepcopy(params_json or {})

    if task_type == "run_script" and "script_encrypted" in restored:
        restored["script"] = fernet.decrypt(restored["script_encrypted"].encode("utf-8")).decode("utf-8")
        restored.pop("script_encrypted", None)

    return restored


def redact_sensitive_params(task_type: str, params_json: dict[str, Any] | None) -> dict[str, Any]:
    ensure_supported_task_type(task_type)
    redacted = deepcopy(params_json or {})

    if task_type == "run_script":
        redacted.pop("script_encrypted", None)
        if "script_checksum" in redacted:
            redacted["script_stored"] = True

    return redacted
