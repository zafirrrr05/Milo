"""
test_openai_and_commit_orian_integration.py — Tasks 7-9 for the remaining
two call sites: openai_chat_completion and _git_auto_commit.
"""

import json
import pytest
import agents.orchestrator as orchestrator


async def _collect(agen):
    return [item async for item in agen]


class TestOpenAIChatCompletionOrianPath:
    async def test_streaming_success_routes_through_orian(self, monkeypatch):
        async def fake_stream(**kwargs):
            yield "hi there"

        monkeypatch.setattr(orchestrator, "orian_chat_stream", fake_stream)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)

        chunks = await _collect(orchestrator.openai_chat_completion(
            messages=[{"role": "user", "content": "hi"}], stream=True,
        ))
        parsed = [json.loads(c) for c in chunks]
        contents = [c["choices"][0]["delta"].get("content") for c in parsed if c["choices"][0]["delta"].get("content")]
        assert contents == ["hi there"]
        assert parsed[-1]["choices"][0]["finish_reason"] == "stop"

    async def test_non_streaming_success_routes_through_orian(self, monkeypatch):
        async def fake_once(**kwargs):
            return "the full answer"

        monkeypatch.setattr(orchestrator, "orian_chat_once", fake_once)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)

        chunks = await _collect(orchestrator.openai_chat_completion(
            messages=[{"role": "user", "content": "hi"}], stream=False,
        ))
        parsed = json.loads(chunks[0])
        assert parsed["choices"][0]["message"]["content"] == "the full answer"

    async def test_mid_stream_failure_does_not_fall_back(self, monkeypatch):
        async def fake_stream_partial_then_fails(**kwargs):
            yield "partial"
            raise RuntimeError("died")

        called_ollama = {"value": False}
        def fail_if_called(*a, **kw):
            called_ollama["value"] = True
            raise AssertionError("must not fall back mid-stream")

        monkeypatch.setattr(orchestrator, "orian_chat_stream", fake_stream_partial_then_fails)
        monkeypatch.setattr(orchestrator.httpx, "AsyncClient", fail_if_called)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)

        chunks = await _collect(orchestrator.openai_chat_completion(
            messages=[{"role": "user", "content": "hi"}], stream=True,
        ))
        assert called_ollama["value"] is False
        assert any("error" in json.loads(c) for c in chunks)

    async def test_orian_failure_before_output_falls_back(self, monkeypatch, httpx_mock):
        async def fake_stream_fails(**kwargs):
            raise RuntimeError("down")
            yield  # pragma: no cover

        monkeypatch.setattr(orchestrator, "orian_chat_stream", fake_stream_fails)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)
        httpx_mock.add_response(
            url="http://localhost:11434/api/chat",
            content=b'{"message":{"content":"from ollama"},"done":true}\n',
        )
        chunks = await _collect(orchestrator.openai_chat_completion(
            messages=[{"role": "user", "content": "hi"}], stream=True,
        ))
        parsed = [json.loads(c) for c in chunks]
        contents = [c["choices"][0]["delta"].get("content") for c in parsed if c["choices"][0]["delta"].get("content")]
        assert contents == ["from ollama"]


class TestGitAutoCommitOrianPath:
    async def test_uses_orian_commit_message_when_available(self, tmp_path, monkeypatch):
        (tmp_path / ".git").mkdir()

        async def fake_once(**kwargs):
            return "Add todo list feature"

        monkeypatch.setattr(orchestrator, "orian_chat_once", fake_once)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)

        # subprocess.run would fail without a real git repo set up beyond
        # `.git` existing — patch it out, this test is about message
        # selection, not real git behavior.
        calls = []
        monkeypatch.setattr(
            orchestrator.subprocess, "run",
            lambda *a, **kw: calls.append(a)
        )

        await orchestrator._git_auto_commit(str(tmp_path), "added todo list")

        commit_call = [c for c in calls if "commit" in c[0]]
        assert commit_call
        assert commit_call[0][0][-1] == "Add todo list feature"

    async def test_falls_back_to_ollama_message_on_orian_failure(self, tmp_path, monkeypatch, httpx_mock):
        (tmp_path / ".git").mkdir()

        async def fake_once_fails(**kwargs):
            raise RuntimeError("down")

        monkeypatch.setattr(orchestrator, "orian_chat_once", fake_once_fails)
        monkeypatch.setattr(orchestrator, "USE_ORIAN", True)
        httpx_mock.add_response(
            url="http://localhost:11434/api/generate",
            json={"response": "Fix bug in parser"},
        )

        calls = []
        monkeypatch.setattr(
            orchestrator.subprocess, "run",
            lambda *a, **kw: calls.append(a)
        )

        await orchestrator._git_auto_commit(str(tmp_path), "fixed a bug")

        commit_call = [c for c in calls if "commit" in c[0]]
        assert commit_call
        assert commit_call[0][0][-1] == "Fix bug in parser"
