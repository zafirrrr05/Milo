"""
test_file_writer_orian_integration.py — Tasks 7, 8, 9 for the build pipeline
(architect_phase streaming, _generate_file_content non-streaming).
"""

import pytest
import agents.file_writer as file_writer


async def _collect(agen):
    return [item async for item in agen]


class TestArchitectPhaseOrianPath:
    async def test_success_routes_through_orian(self, monkeypatch):
        async def fake_stream(**kwargs):
            for chunk in ['```json\n{"files": []}\n```']:
                yield chunk

        called_ollama = {"value": False}
        def fail_if_called(*a, **kw):
            called_ollama["value"] = True
            raise AssertionError("should not reach Ollama when ORIAN succeeds")

        monkeypatch.setattr(file_writer, "orian_chat_stream", fake_stream)
        monkeypatch.setattr(file_writer.httpx, "AsyncClient", fail_if_called)
        monkeypatch.setattr(file_writer, "USE_ORIAN", True)

        events = await _collect(file_writer.architect_phase("build a todo app", "/tmp/proj"))

        assert called_ollama["value"] is False
        assert any(e["type"] == "log" and e["data"].get("phase") == "architect_done" for e in events)

    async def test_orian_failure_before_output_falls_back_to_ollama(self, monkeypatch, httpx_mock):
        async def fake_stream_fails(**kwargs):
            raise RuntimeError("ORIAN down")
            yield  # pragma: no cover

        monkeypatch.setattr(file_writer, "orian_chat_stream", fake_stream_fails)
        monkeypatch.setattr(file_writer, "USE_ORIAN", True)

        httpx_mock.add_response(
            url="http://localhost:11434/api/generate",
            content=b'{"response":"```json\\n{\\"files\\": []}\\n```","done":true}\n',
        )

        events = await _collect(file_writer.architect_phase("build a todo app", "/tmp/proj"))
        assert any(e["type"] == "log" and e["data"].get("phase") == "architect_done" for e in events)

    async def test_orian_mid_stream_failure_does_not_fall_back(self, monkeypatch):
        async def fake_stream_partial_then_fails(**kwargs):
            yield '```json\n{"files"'
            raise RuntimeError("died mid-stream")

        called_ollama = {"value": False}
        def fail_if_called(*a, **kw):
            called_ollama["value"] = True
            raise AssertionError("must not fall back after partial output")

        monkeypatch.setattr(file_writer, "orian_chat_stream", fake_stream_partial_then_fails)
        monkeypatch.setattr(file_writer.httpx, "AsyncClient", fail_if_called)
        monkeypatch.setattr(file_writer, "USE_ORIAN", True)

        events = await _collect(file_writer.architect_phase("build a todo app", "/tmp/proj"))

        assert called_ollama["value"] is False
        assert any(e["type"] == "error" and "mid-stream" in e["data"]["message"] for e in events)


class TestGenerateFileContentOrianPath:
    async def test_success_routes_through_orian(self, monkeypatch):
        async def fake_once(**kwargs):
            return "def hello(): pass"

        called_ollama = {"value": False}
        def fail_if_called(*a, **kw):
            called_ollama["value"] = True
            raise AssertionError("should not reach Ollama when ORIAN succeeds")

        monkeypatch.setattr(file_writer, "orian_chat_once", fake_once)
        monkeypatch.setattr(file_writer.httpx, "AsyncClient", fail_if_called)
        monkeypatch.setattr(file_writer, "USE_ORIAN", True)

        result = await file_writer._generate_file_content("coder-model", "write a hello function", "hello.py")

        assert called_ollama["value"] is False
        assert "def hello" in result

    async def test_orian_failure_falls_back_to_ollama(self, monkeypatch, httpx_mock):
        async def fake_once_fails(**kwargs):
            raise RuntimeError("ORIAN down")

        monkeypatch.setattr(file_writer, "orian_chat_once", fake_once_fails)
        monkeypatch.setattr(file_writer, "USE_ORIAN", True)

        httpx_mock.add_response(
            url="http://localhost:11434/api/generate",
            json={"response": "def hello(): pass"},
        )

        result = await file_writer._generate_file_content("coder-model", "write a hello function", "hello.py")
        assert "def hello" in result

    async def test_use_orian_false_goes_straight_to_ollama(self, monkeypatch, httpx_mock):
        monkeypatch.setattr(file_writer, "USE_ORIAN", False)
        httpx_mock.add_response(
            url="http://localhost:11434/api/generate",
            json={"response": "def hello(): pass"},
        )
        result = await file_writer._generate_file_content("coder-model", "write a hello function", "hello.py")
        assert "def hello" in result
