# utils/fingerprint.py
import hashlib
import json
from typing import Any


def _normalize(value: Any):
    """
    Normalize values to ensure deterministic fingerprinting.
    """
    if value is None:
        return None
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (list, tuple)):
        return sorted(_normalize(v) for v in value)
    if isinstance(value, dict):
        return {k: _normalize(v) for k, v in sorted(value.items())}
    return value


def compute_agent_fingerprint(name: str, config: dict) -> str:
    """
    Compute a deterministic fingerprint for an agent configuration.

    NOTE:
    - Fingerprint represents *agent behavior*, not runtime state.
    - Change fingerprint_version ONLY when fingerprint logic changes.
    """

    payload = {
        # Identity
        "name": name,

        # Core behavior
        "model": config.get("model"),
        "instructions": config.get("instructions"),
        "content_type": config.get("content_type", "application/json"),

        # Tools
        "tools": [
            tool.name if hasattr(tool, "name") else str(tool)
            for tool in config.get("tools", []) or []
        ],
        "tool_resources": config.get("tool_resources"),

        # Generation behavior
        "temperature": config.get("temperature"),
        "top_p": config.get("top_p"),
        "response_format": (
            config.get("response_format").__name__
            if hasattr(config.get("response_format"), "__name__")
            else config.get("response_format")
        ),

        # Metadata (non-functional but explicit)
        "metadata": config.get("metadata"),

        # Fingerprint schema control
        "fingerprint_version": config.get("fingerprint_version"),
    }

    normalized_payload = _normalize(payload)

    serialized = json.dumps(normalized_payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()
