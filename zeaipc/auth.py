import json
import os
from pathlib import Path

CONFIG_PATH = Path.home() / ".zeaipc" / "config.json"


def save_api_key(api_key: str) -> Path:
    """Save your ZikriyonAI API key locally in ~/.zeaipc/config.json."""
    api_key = (api_key or "").strip()
    if not api_key:
        raise ValueError("API key cannot be empty.")
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps({"api_key": api_key}, indent=2), encoding="utf-8")
    try:
        os.chmod(CONFIG_PATH, 0o600)
    except OSError:
        pass
    return CONFIG_PATH


def resolve_api_key(api_key: str | None = None) -> str | None:
    """Priority: direct argument -> ZIKRIYONAI_API_KEY env -> ~/.zeaipc/config.json."""
    if api_key and api_key.strip():
        return api_key.strip()
    env_key = os.getenv("ZIKRIYONAI_API_KEY", "").strip()
    if env_key:
        return env_key
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            saved = str(data.get("api_key", "")).strip()
            if saved:
                return saved
        except (OSError, json.JSONDecodeError):
            return None
    return None
