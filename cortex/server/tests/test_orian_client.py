"""
test_orian_client.py — Task 6: the ORIAN client shim. Mocks the HTTP layer
(pytest_httpx) since no real ORIAN instance runs in this environment —
verifies the shim's request shape and response parsing, not real inference.
"""

import json
import pytest

from orian_client import (
    orian_chat_stream,
    orian_chat_once,
    task_complexity_for_role,
    _orian_meta,
)


class TestTaskComplexityHeuristic:
    def test_high_complexity_roles(self):
        for role in ("architect", "coder", "debug", "review"):
            assert task_complexity_for_role(role) == "high"

    def test_quick_is_low(self):
        assert task_complexity_for_role("quick") == "low"

    def test_explain_and_unknown_are_medium(self):
        assert task_complexity_for_role("explain") == "medium"
        assert task_complexity_for_role("something_new") == "medium"


class TestOrianMeta:
    def test_known_role_passed_through_as_agent_type(self):
        meta = _orian_meta("coder", session_id="s1")
        assert meta["agent_type"] == "coder"
        assert meta["task_complexity"] == "high"
        assert meta["session_id"] == "s1"

    def test_unrecognized_role_becomes_unknown_agent_type(self):
        meta = _orian_meta("some_future_role")
        assert meta["agent_type"] == "unknown"


@pytest.mark.asyncio
class TestOrianChatStream:
    async def test_yields_content_deltas_from_sse(self, httpx_mock):
        sse_body = (
            'data: {"choices":[{"delta":{"content":"Hel"}}]}\n\n'
            'data: {"choices":[{"delta":{"content":"lo"}}]}\n\n'
            'data: {"choices":[{"delta":{}}],"finish_reason":"stop"}\n\n'
            "data: [DONE]\n\n"
        )
        httpx_mock.add_response(
            url="http://localhost:8080/v1/chat/completions",
            content=sse_body.encode(),
            headers={"content-type": "text/event-stream"},
        )

        chunks = [
            c async for c in orian_chat_stream(
                messages=[{"role": "user", "content": "hi"}],
                model="gpt2", role="coder", session_id="s1",
            )
        ]
        assert chunks == ["Hel", "lo"]

    async def test_request_carries_orian_meta(self, httpx_mock):
        httpx_mock.add_response(
            content=b'data: [DONE]\n\n',
            headers={"content-type": "text/event-stream"},
        )
        async for _ in orian_chat_stream(
            messages=[{"role": "user", "content": "hi"}],
            model="gpt2", role="architect", session_id="s42",
        ):
            pass

        request = httpx_mock.get_requests()[0]
        body = json.loads(request.content)
        assert body["orian_meta"]["agent_type"] == "architect"
        assert body["orian_meta"]["task_complexity"] == "high"
        assert body["orian_meta"]["session_id"] == "s42"
        assert body["stream"] is True

    async def test_error_chunk_raises(self, httpx_mock):
        httpx_mock.add_response(
            content=b'data: {"error":{"message":"boom"}}\n\ndata: [DONE]\n\n',
            headers={"content-type": "text/event-stream"},
        )
        with pytest.raises(RuntimeError, match="boom"):
            async for _ in orian_chat_stream(
                messages=[{"role": "user", "content": "hi"}], model="gpt2", role="coder",
            ):
                pass

    async def test_http_error_status_raises(self, httpx_mock):
        httpx_mock.add_response(status_code=503)
        with pytest.raises(Exception):
            async for _ in orian_chat_stream(
                messages=[{"role": "user", "content": "hi"}], model="gpt2", role="coder",
            ):
                pass


@pytest.mark.asyncio
class TestOrianChatOnce:
    async def test_returns_content_string(self, httpx_mock):
        httpx_mock.add_response(
            json={"choices": [{"message": {"content": "the answer"}}]}
        )
        result = await orian_chat_once(
            messages=[{"role": "user", "content": "hi"}], model="gpt2", role="quick",
        )
        assert result == "the answer"

    async def test_non_streaming_request_shape(self, httpx_mock):
        httpx_mock.add_response(
            json={"choices": [{"message": {"content": "ok"}}]}
        )
        await orian_chat_once(
            messages=[{"role": "user", "content": "hi"}], model="gpt2", role="quick",
        )
        body = json.loads(httpx_mock.get_requests()[0].content)
        assert body["stream"] is False
        assert body["orian_meta"]["task_complexity"] == "low"
