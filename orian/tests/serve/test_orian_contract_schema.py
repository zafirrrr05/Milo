"""
test_orian_contract_schema.py — Task 1: orian_meta/orian_debug fields on the
proxy schemas. Verifies the compatibility guarantee the whole contract
depends on: a plain OpenAI request (no orian_meta) must still work exactly
as before.
"""

from orian_serve.proxy.openai_compat import ChatCompletionRequest, ChatMessage, build_response
from orian_serve.contract import OrianMeta, OrianDebug


class TestOrianMetaOptional:
    def test_request_without_orian_meta_still_valid(self):
        req = ChatCompletionRequest(messages=[ChatMessage(role="user", content="hi")])
        assert req.orian_meta is None

    def test_request_with_orian_meta_populated(self):
        req = ChatCompletionRequest(
            messages=[ChatMessage(role="user", content="hi")],
            orian_meta=OrianMeta(agent_type="coder", task_complexity="high"),
        )
        assert req.orian_meta.agent_type == "coder"
        assert req.orian_meta.task_complexity == "high"

    def test_orian_meta_defaults_when_object_present_but_fields_omitted(self):
        req = ChatCompletionRequest(
            messages=[ChatMessage(role="user", content="hi")],
            orian_meta=OrianMeta(),
        )
        assert req.orian_meta.agent_type == "unknown"
        assert req.orian_meta.task_complexity == "medium"


class TestBuildResponseWithDebug:
    def test_response_without_debug_unaffected(self):
        resp = build_response(prompt="hi", response_text="hello")
        assert resp.orian_debug is None
        assert resp.choices[0].message.content == "hello"  # unchanged behavior

    def test_response_with_debug_populated(self):
        debug = OrianDebug(device="cpu", cache_hit="miss", latency_ms=12.3)
        resp = build_response(prompt="hi", response_text="hello", orian_debug=debug)
        assert resp.orian_debug.device == "cpu"
        assert resp.orian_debug.cache_hit == "miss"
