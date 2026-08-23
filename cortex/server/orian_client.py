"""
orian_client.py — ORIAN client shim (implementation.md Task 6).

Wraps both of Cortex's existing Ollama call shapes into ORIAN's
/v1/chat/completions schema:
  - messages-list, streaming  (run_chat, openai_chat_completion)
  - raw-prompt + system       (architect_phase: streaming;
                                _generate_file_content, _git_auto_commit:
                                non-streaming)

Task 0.5's first-draft task_complexity heuristic lives HERE, not in ORIAN's
Device Registry — ORIAN's registry only knows task_complexity -> device;
deciding task_complexity FROM agent_type is Cortex's job as the caller that
actually knows what each role is being asked to do. Revisited with real
data in Phase 3 (implementation.md Task 18) — this is a first guess, not a
tuned value, exactly as spec.md documents it.
"""

import json
from typing import AsyncGenerator, Optional

import httpx

from config.models import ORIAN_BASE

# Task 0.5 first-draft heuristic (see module docstring).
HIGH_COMPLEXITY_ROLES = frozenset({"architect", "coder", "debug", "review"})

# ORIAN's ChatCompletionRequest caps max_tokens at 4096 (orian_serve/proxy/
# openai_compat.py). Cortex's original Ollama calls requested up to 16384
# for file generation (_generate_file_content). Clamping here is a REAL,
# KNOWN Phase 1 limitation, not a rounding detail: large files may come back
# truncated compared to what Ollama would produce. Not silently absorbed —
# see BUILD.md and implementation.md Phase 2.
ORIAN_MAX_TOKENS_LIMIT = 4096


def _clamp_max_tokens(max_tokens: int) -> int:
    return min(max_tokens, ORIAN_MAX_TOKENS_LIMIT)


def task_complexity_for_role(role: str) -> str:
    if role in HIGH_COMPLEXITY_ROLES:
        return "high"
    if role == "quick":
        return "low"
    return "medium"  # explain, unknown roles


def _to_messages(prompt: str, system: Optional[str] = None) -> list[dict]:
    """Wraps a raw prompt (the /api/generate shape) as ORIAN's messages list."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    return messages


def _orian_meta(role: str, session_id: Optional[str] = None) -> dict:
    return {
        "agent_type": role if role in (
            "architect", "coder", "debug", "quick", "explain", "review"
        ) else "unknown",
        "task_complexity": task_complexity_for_role(role),
        "session_id": session_id,
    }


async def orian_chat_stream(
    messages: list[dict],
    model: str,
    role: str,
    session_id: Optional[str] = None,
    temperature: float = 1.0,
    max_tokens: int = 100,
    timeout: float = 300.0,
) -> AsyncGenerator[str, None]:
    """
    Yields content deltas from ORIAN's SSE stream — same granularity as
    Ollama's /api/chat NDJSON deltas, so callers don't need to change their
    consumption logic beyond swapping the source.

    Raises on any failure (connection, timeout, non-2xx, malformed SSE) so
    callers can catch it and fall back to direct Ollama (Task 9).
    """
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "temperature": temperature,
        "max_tokens": _clamp_max_tokens(max_tokens),
        "orian_meta": _orian_meta(role, session_id),
    }
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream(
            "POST", f"{ORIAN_BASE}/v1/chat/completions", json=payload
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data = line[len("data: "):].strip()
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                if "error" in chunk:
                    raise RuntimeError(f"ORIAN error: {chunk['error'].get('message')}")
                delta = chunk["choices"][0]["delta"].get("content", "")
                if delta:
                    yield delta


async def orian_chat_once(
    messages: list[dict],
    model: str,
    role: str,
    session_id: Optional[str] = None,
    temperature: float = 1.0,
    max_tokens: int = 100,
    timeout: float = 300.0,
) -> str:
    """Non-streaming counterpart. Raises on failure (Task 9 handles fallback)."""
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "temperature": temperature,
        "max_tokens": _clamp_max_tokens(max_tokens),
        "orian_meta": _orian_meta(role, session_id),
    }
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(f"{ORIAN_BASE}/v1/chat/completions", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]
