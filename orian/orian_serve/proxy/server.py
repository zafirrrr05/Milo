"""
server.py — FastAPI proxy server exposing an OpenAI-compatible API.

Run with: uvicorn orian_serve.proxy.server:app --port 8080
Or via Docker: docker run orian-serve --port 8080
"""

import json
import time
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from orian_serve.proxy.openai_compat import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    build_response,
)
from orian_serve.proxy.router import Router

app = FastAPI(
    title="ORIAN Serve",
    description="Optimized Resource-aware Inference & Adaptive Networking — LLM gateway",
    version="0.1.0",
)

# Global gate — set up at startup
_gate = None


def configure(gate: "LLMGate") -> None:
    """Configure the global LLMGate instance used by the server."""
    global _gate
    _gate = gate


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "orian-serve"}


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """OpenAI-compatible chat completions endpoint. Streams SSE when
    request.stream is true, otherwise returns a single ChatCompletionResponse
    (unchanged behavior for non-streaming callers)."""
    global _gate

    if _gate is None:
        raise HTTPException(status_code=503, detail="ORIAN gate not configured")

    # Extract prompt from messages
    prompt = " ".join(m.content for m in request.messages if m.role == "user")
    if not prompt:
        raise HTTPException(status_code=400, detail="No user message found")

    if request.stream:
        return StreamingResponse(
            _stream_chat_completion(prompt, request),
            media_type="text/event-stream",
        )

    task_complexity = request.orian_meta.task_complexity if request.orian_meta else "medium"
    agent_type = request.orian_meta.agent_type if request.orian_meta else "unknown"

    try:
        response_text, debug = _gate.complete_with_debug(
            prompt=prompt,
            max_tokens=request.max_tokens,
            high_priority=bool(request.priority),
            task_complexity=task_complexity,
            agent_type=agent_type,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return build_response(
        prompt=prompt,
        response_text=response_text,
        model=request.model,
        orian_debug=debug,
    )


def _stream_chat_completion(prompt: str, request: ChatCompletionRequest):
    """Yields OpenAI-style SSE chunks: 'data: {json}\\n\\n' per delta,
    terminated by 'data: [DONE]\\n\\n' — matches the shape CORTEX's own
    /v1/chat/completions route already produces, so the ORIAN client shim
    on CORTEX's side needs no extra translation."""
    completion_id = f"chatcmpl-{uuid.uuid4().hex[:24]}"
    created = int(time.time())
    task_complexity = request.orian_meta.task_complexity if request.orian_meta else "medium"

    try:
        for delta in _gate.complete_stream(
            prompt=prompt,
            max_tokens=request.max_tokens,
            high_priority=bool(request.priority),
            task_complexity=task_complexity,
        ):
            chunk = {
                "id": completion_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": request.model,
                "choices": [{
                    "index": 0,
                    "delta": {"content": delta},
                    "finish_reason": None,
                }],
            }
            yield f"data: {json.dumps(chunk)}\n\n"
    except Exception as e:
        error_chunk = {"error": {"message": str(e), "type": "orian_error"}}
        yield f"data: {json.dumps(error_chunk)}\n\n"
        yield "data: [DONE]\n\n"
        return

    final_chunk = {
        "id": completion_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": request.model,
        "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
    }
    yield f"data: {json.dumps(final_chunk)}\n\n"
    yield "data: [DONE]\n\n"


@app.get("/v1/metrics")
async def metrics() -> dict:
    """Return current cache and system metrics."""
    global _gate
    if _gate is None:
        return {}
    return _gate.metrics()
