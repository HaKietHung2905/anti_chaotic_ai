"""
/api/settings — runtime config (API key, health check)
Lets the frontend set ANTHROPIC_API_KEY in the server process at runtime,
so autofill works without restarting uvicorn.
"""
from __future__ import annotations
import os
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()
ROOT = Path(__file__).resolve().parents[2]


class KeyPayload(BaseModel):
    api_key: str


@router.get("/")
async def get_settings():
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    return {
        "api_key_set": bool(key),
        "api_key_preview": f"{key[:8]}...{key[-4:]}" if len(key) > 12 else ("set" if key else ""),
    }


@router.post("/api-key")
async def set_api_key(payload: KeyPayload):
    """Set ANTHROPIC_API_KEY in the running server process + write to .env."""
    key = payload.api_key.strip()
    if not key:
        return {"ok": False, "error": "Empty key"}

    # 1. Set in current process immediately (autofill picks it up on next call)
    os.environ["ANTHROPIC_API_KEY"] = key

    # 2. Persist to .env so it survives server restarts
    env_path = ROOT / ".env"
    lines = env_path.read_text().splitlines() if env_path.exists() else []
    new_lines = [l for l in lines if not l.startswith("ANTHROPIC_API_KEY")]
    new_lines.append(f'ANTHROPIC_API_KEY={key}')
    env_path.write_text("\n".join(new_lines) + "\n")

    return {"ok": True, "api_key_preview": f"{key[:8]}...{key[-4:]}"}