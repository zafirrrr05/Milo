"""
test_llmgate_device_integration.py — Tasks 1, 3, 4, 5 wired together through
the real LLMGate (not just DeviceRegistry in isolation). Uses fake backends
for the same reason as test_device_registry.py: no real GPU/llama-server
available in this environment.
"""

from orian_serve.LLMgate import LLMGate


class FakeEngine:
    """cpu backend — mimics orian_infer.Engine's minimal interface."""
    def generate(self, prompt, max_tokens=100, **kw):
        return f"cpu-response:{prompt}"
    def generate_stream(self, prompt, max_tokens=100, **kw):
        yield f"cpu-response:{prompt}"


class TestLLMGateWithDebug:
    def _gate(self, gpu_backend=None):
        # rate_limit_capacity set high to sidestep a PRE-EXISTING bug in
        # PriorityLanes' default capacity/cost-estimator combination (confirmed
        # present on a pristine upstream clone too, unrelated to this work —
        # see BUILD.md). These tests are about Tasks 1/3/4/5, not that bug.
        return LLMGate(
            backend=FakeEngine(),
            gpu_backend=gpu_backend,
            start_system_monitor=False,
            drift_monitoring=False,
            cache_threshold=0.5,
            rate_limit_capacity=1_000_000.0,
        )

    def test_complete_returns_plain_string_unchanged(self):
        gate = self._gate()
        assert gate.complete("hello") == "cpu-response:hello"

    def test_complete_with_debug_reports_cpu_on_miss(self):
        gate = self._gate()
        text, debug = gate.complete_with_debug("hello", task_complexity="low")
        assert text == "cpu-response:hello"
        assert debug["device"] == "cpu"
        assert debug["cache_hit"] == "miss"
        assert debug["degraded"] is False

    def test_complete_with_debug_reports_l1_hit_on_repeat(self):
        gate = self._gate()
        gate.complete_with_debug("hello")
        _, debug = gate.complete_with_debug("hello")
        assert debug["cache_hit"] == "l1"
        assert debug["device"] is None  # no backend touched on a cache hit

    def test_high_complexity_without_gpu_configured_still_serves_from_cpu(self):
        gate = self._gate(gpu_backend=None)
        text, debug = gate.complete_with_debug("hello", task_complexity="high")
        assert debug["device"] == "cpu"  # no gpu configured -> cpu-only, as before

    def test_agent_breakdown_tracks_per_agent_type(self):
        gate = self._gate()
        gate.complete_with_debug("a", agent_type="coder")
        gate.complete_with_debug("b", agent_type="coder")
        gate.complete_with_debug("c", agent_type="architect")

        breakdown = gate.agent_breakdown()
        assert breakdown["coder"]["count"] == 2
        assert breakdown["architect"]["count"] == 1
        assert breakdown["coder"]["avg_latency_ms"] >= 0

    def test_metrics_includes_agent_breakdown(self):
        gate = self._gate()
        gate.complete_with_debug("a", agent_type="quick")
        m = gate.metrics()
        assert "agent_breakdown" in m
        assert m["agent_breakdown"]["quick"]["count"] == 1

    def test_backward_compat_complete_without_agent_type_still_works(self):
        """Existing callers (pre-Task-5) never pass agent_type — must not break."""
        gate = self._gate()
        result = gate.complete("no agent type given")
        assert result == "cpu-response:no agent type given"
        assert gate.agent_breakdown()["unknown"]["count"] == 1
