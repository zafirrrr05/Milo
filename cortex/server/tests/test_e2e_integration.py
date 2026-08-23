"""
test_e2e_integration.py — Task 10. Starts ORIAN's real FastAPI server
(orian_serve.proxy.server) on a live local port and exercises it with
CORTEX's real orian_client.py code making real HTTP/SSE requests — not
mocks on either side.

What this DOES verify for real: the actual wire protocol (request shape,
SSE framing, orian_meta/orian_debug round-trip) between the two real
codebases.

What this does NOT verify (sandbox limitation, not skipped silently): real
model output quality — no GPT-2/llama.cpp weights are reachable from this
environment (no huggingface.co access), so ORIAN's backend here is a fake
text generator standing in for the real engine. See BUILD.md for what still
needs verification on real hardware before Phase 1 sign-off.

Run directly: python3 -m pytest tests/test_e2e_integration.py -v
(lives in Cortex's test tree since it exercises Cortex's real client code
against a live ORIAN instance it starts itself)
"""

import asyncio
import sys
import threading
import time

import httpx
import pytest
import uvicorn

sys.path.insert(0, "../../orian")  # so orian_serve is importable in this process

from orian_serve.LLMgate import LLMGate
from orian_serve.proxy import server as orian_server

import orian_client


class FakeGenEngine:
    """Stands in for orian_infer.Engine — no real weights in this sandbox."""

    def generate(self, prompt, max_tokens=100, **kw):
        return f"[fake response to: {prompt[:40]}]"

    def generate_stream(self, prompt, max_tokens=100, **kw):
        for word in f"fake streamed response to {prompt[:20]}".split():
            yield word + " "


PORT = 18080


@pytest.fixture(scope="module")
def live_orian_server():
    """Starts the REAL orian_serve FastAPI app on a real local port."""
    gate = LLMGate(
        backend=FakeGenEngine(),
        start_system_monitor=False,
        drift_monitoring=False,
        rate_limit_capacity=1_000_000.0,  # sidestep the pre-existing rate-limiter bug — see BUILD.md
    )
    orian_server.configure(gate)

    config = uvicorn.Config(orian_server.app, host="127.0.0.1", port=PORT, log_level="warning")
    uv_server = uvicorn.Server(config)

    thread = threading.Thread(target=lambda: asyncio.run(uv_server.serve()), daemon=True)
    thread.start()

    for _ in range(50):  # wait for it to actually be up
        try:
            httpx.get(f"http://127.0.0.1:{PORT}/health", timeout=0.2)
            break
        except httpx.ConnectError:
            time.sleep(0.1)
    else:
        pytest.fail("live ORIAN server never came up")

    yield f"http://127.0.0.1:{PORT}"

    uv_server.should_exit = True
    thread.join(timeout=5)


@pytest.fixture(autouse=True)
def point_shim_at_live_server(live_orian_server, monkeypatch):
    monkeypatch.setattr(orian_client, "ORIAN_BASE", live_orian_server)


class TestRealHTTPHealthAndMetrics:
    def test_health_endpoint_reachable(self, live_orian_server):
        resp = httpx.get(f"{live_orian_server}/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
class TestRealChatFlow:
    async def test_streaming_chat_over_real_http(self):
        """Case A from orian_cortex_feature.txt, exercised for real."""
        chunks = [
            c async for c in orian_client.orian_chat_stream(
                messages=[{"role": "user", "content": "hello there"}],
                model="gpt2", role="quick", session_id="e2e-1",
            )
        ]
        assert "".join(chunks).strip() != ""
        assert "fake streamed response" in "".join(chunks)

    async def test_non_streaming_chat_over_real_http(self):
        result = await orian_client.orian_chat_once(
            messages=[{"role": "user", "content": "a distinct non-streaming prompt"}],
            model="gpt2", role="explain", session_id="e2e-2",
        )
        assert "fake response" in result

    async def test_orian_debug_round_trips_over_real_http(self, live_orian_server):
        """Confirms the orian_meta -> orian_debug contract actually works
        over the wire, not just in isolated schema tests."""
        resp = httpx.post(
            f"{live_orian_server}/v1/chat/completions",
            json={
                "model": "gpt2",
                "messages": [{"role": "user", "content": "test"}],
                "stream": False,
                "orian_meta": {"agent_type": "coder", "task_complexity": "high"},
            },
        )
        data = resp.json()
        assert data["orian_debug"]["cache_hit"] in ("miss", "l1", "l2")
        assert data["orian_debug"]["device"] == "cpu"  # no gpu configured in this test server

    async def test_agent_breakdown_reflects_real_traffic(self, live_orian_server):
        await orian_client.orian_chat_once(
            messages=[{"role": "user", "content": "unique prompt for breakdown test"}],
            model="gpt2", role="review", session_id="e2e-3",
        )
        metrics = httpx.get(f"{live_orian_server}/v1/metrics").json()
        assert "review" in metrics["agent_breakdown"]
        assert metrics["agent_breakdown"]["review"]["count"] >= 1


@pytest.mark.asyncio
class TestRealBuildFlow:
    async def test_architect_and_file_generation_over_real_http(self, tmp_path, monkeypatch):
        """Case B from orian_cortex_feature.txt: architect -> coder, both
        hitting the real live ORIAN server via file_writer.py's actual code."""
        import agents.file_writer as file_writer
        monkeypatch.setattr(file_writer, "USE_ORIAN", True)

        events = [
            e async for e in file_writer.architect_phase("a tiny cli tool", str(tmp_path))
        ]
        stream_events = [e for e in events if e["type"] == "architect_stream"]
        assert stream_events  # real deltas actually arrived over HTTP

        content = await file_writer._generate_file_content(
            "gpt2", "write a hello world script", "hello.py"
        )
        assert content is not None
