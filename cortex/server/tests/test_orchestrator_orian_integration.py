"""
test_orchestrator_orian_integration.py — Tasks 7, 8, 9: the three non-aider
call sites actually routed through ORIAN, with fallback to Ollama, and the
mid-stream-failure guard (don't fall back after partial output already
yielded — see orian_client usage in orchestrator.py for why).
"""

import pytest
import agents.orchestrator as orchestrator


@pytest.fixture(autouse=True)
def stub_db_writes(monkeypatch):
    """add_event/update_token_usage are aiosqlite-backed — stub them so
    these tests don't need a real DB. add_to_conversation is in-memory,
    left as-is."""
    async def noop(*args, **kwargs):
        return None
    monkeypatch.setattr(orchestrator, "add_event", noop)
    monkeypatch.setattr(orchestrator, "update_token_usage", noop)


@pytest.fixture(autouse=True)
def clear_conversation_memory():
    orchestrator._conversation_memory.clear()
    yield
    orchestrator._conversation_memory.clear()


async def _collect(agen):
    return [item async for item in agen]


class TestRunChatOrianPath:
    async def test_success_routes_through_orian_not_ollama(self, monkeypatch):
        async def fake_orian_stream(**kwargs):
            for chunk in ["Hel", "lo"]:
                yield chunk

        called_ollama = {"value": False}

        def fail_if_called(*a, **kw):
            called_ollama["value"] = True
            raise AssertionError("should not reach Ollama when ORIAN succeeds")

        monkeypatch.setattr(orchestrator, "orian_chat_stream", fake_orian_stream)
        monkeypatch.setattr(orchestrator.httpx, "AsyncClient", fail_if_called)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)

        events = await _collect(orchestrator.run_chat("hi", "quick", "s1"))

        deltas = [e["data"]["delta"] for e in events if e["type"] == "chat_stream"]
        assert deltas == ["Hel", "lo"]
        assert called_ollama["value"] is False

    async def test_orian_failure_before_any_output_falls_back_to_ollama(self, monkeypatch, httpx_mock):
        async def fake_orian_stream_fails(**kwargs):
            raise RuntimeError("ORIAN unreachable")
            yield  # pragma: no cover — makes this an async generator

        monkeypatch.setattr(orchestrator, "orian_chat_stream", fake_orian_stream_fails)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)

        httpx_mock.add_response(
            url="http://localhost:11434/api/chat",
            content=b'{"message":{"content":"from ollama"},"done":true,"eval_count":1,"prompt_eval_count":1}\n',
        )

        events = await _collect(orchestrator.run_chat("hi", "quick", "s2"))

        deltas = [e["data"]["delta"] for e in events if e["type"] == "chat_stream"]
        assert deltas == ["from ollama"]

    async def test_orian_failure_mid_stream_does_not_fall_back(self, monkeypatch):
        """The bug this guards against: falling back after partial ORIAN
        output was already yielded would produce a second, overlapping
        stream and corrupt the conversation."""
        async def fake_orian_stream_partial_then_fails(**kwargs):
            yield "partial "
            raise RuntimeError("ORIAN died mid-stream")

        called_ollama = {"value": False}

        def fail_if_called(*a, **kw):
            called_ollama["value"] = True
            raise AssertionError("must not fall back after partial output")

        monkeypatch.setattr(orchestrator, "orian_chat_stream", fake_orian_stream_partial_then_fails)
        monkeypatch.setattr(orchestrator.httpx, "AsyncClient", fail_if_called)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)

        events = await _collect(orchestrator.run_chat("hi", "quick", "s3"))

        assert called_ollama["value"] is False
        assert any(e["type"] == "error" for e in events)
        deltas = [e["data"]["delta"] for e in events if e["type"] == "chat_stream"]
        assert deltas == ["partial "]  # exactly what was yielded before failure, no duplication

    async def test_use_orian_false_goes_straight_to_ollama(self, monkeypatch, httpx_mock):
        monkeypatch.setattr(orchestrator, "USE_ORIAN", False)
        httpx_mock.add_response(
            url="http://localhost:11434/api/chat",
            content=b'{"message":{"content":"direct ollama"},"done":true}\n',
        )
        events = await _collect(orchestrator.run_chat("hi", "quick", "s4"))
        deltas = [e["data"]["delta"] for e in events if e["type"] == "chat_stream"]
        assert deltas == ["direct ollama"]

    async def test_images_present_bypasses_orian_entirely(self, monkeypatch, httpx_mock):
        """Known Phase 1 gap: ORIAN has no image support. Must not silently
        drop images — route straight to Ollama instead."""
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)

        def fail_if_orian_called(**kwargs):
            raise AssertionError("must not call ORIAN when images are attached")
        monkeypatch.setattr(orchestrator, "orian_chat_stream", fail_if_orian_called)

        httpx_mock.add_response(
            url="http://localhost:11434/api/chat",
            content=b'{"message":{"content":"saw the image"},"done":true}\n',
        )
        events = await _collect(orchestrator.run_chat(
            "describe this", "quick", "s5",
            attachments=[{"is_image": True, "data": "base64..."}],
        ))
        deltas = [e["data"]["delta"] for e in events if e["type"] == "chat_stream"]
        assert deltas == ["saw the image"]
