"""Thin provider abstraction. The app works without a key (prompts are shown to copy/paste)."""
from __future__ import annotations

import os

from . import config, db

DEFAULTS = {"anthropic": "claude-sonnet-5-5", "openai": "gpt-4.1-mini"}


def get_config() -> dict:
    provider = db.get_setting("llm_provider") or os.getenv("LLM_PROVIDER", "anthropic")
    provider = provider if provider in DEFAULTS else "anthropic"
    model = (db.get_setting(f"llm_model_{provider}")
             or os.getenv(f"{provider.upper()}_MODEL") or DEFAULTS[provider])
    key = os.getenv(f"{provider.upper()}_API_KEY", "")
    return {"provider": provider, "model": model, "key": key}


def is_configured() -> bool:
    return bool(get_config()["key"].strip())


def complete(system: str, user: str, max_tokens: int = 3500) -> str:
    cfg = get_config()
    if not cfg["key"]:
        return "No API key configured. Add one in Settings, or copy the prompt into any chat model."
    try:
        if cfg["provider"] == "anthropic":
            import anthropic
            client = anthropic.Anthropic(api_key=cfg["key"])
            msg = client.messages.create(model=cfg["model"], max_tokens=max_tokens, system=system,
                                         messages=[{"role": "user", "content": user}])
            return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        from openai import OpenAI
        client = OpenAI(api_key=cfg["key"])
        r = client.chat.completions.create(
            model=cfg["model"], max_tokens=max_tokens,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
        return r.choices[0].message.content or ""
    except Exception as e:  # network, auth, model name...
        return f"LLM call failed ({type(e).__name__}): {e}"


def save_key(provider: str, key: str) -> None:
    """Write/replace the key line in .env (local file only)."""
    var = f"{provider.upper()}_API_KEY"
    lines = config.ENV_PATH.read_text(encoding="utf-8").splitlines() if config.ENV_PATH.exists() else []
    lines = [ln for ln in lines if not ln.startswith(f"{var}=")]
    lines.append(f"{var}={key.strip()}")
    config.ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ[var] = key.strip()
