"""
test_device_registry.py — Task 3/4 tests: cpu/gpu selection heuristic and
the gpu-unhealthy circuit breaker.

No real GPU hardware or llama-server instance is available in CI/this
environment, so the "gpu" backend here is a fake Router-like object — these
tests verify DeviceRegistry's own selection/fallback logic, not real GPU
inference. See BUILD.md for what still needs verification on real hardware.
"""

import pytest
from orian_serve.proxy.device_registry import DeviceRegistry, default_heuristic


class FakeBackend:
    """Stands in for a Router (cpu or gpu). Can be told to fail on demand."""

    def __init__(self, label: str, fail: bool = False):
        self.label = label
        self.fail = fail
        self.calls = 0

    def complete(self, prompt: str, max_tokens: int = 100) -> str:
        self.calls += 1
        if self.fail:
            raise RuntimeError(f"{self.label} backend is down")
        return f"{self.label}:{prompt}"

    def complete_stream(self, prompt: str, max_tokens: int = 100):
        self.calls += 1
        if self.fail:
            raise RuntimeError(f"{self.label} backend is down")
        yield f"{self.label}:{prompt}"


class TestHeuristic:
    def test_high_complexity_prefers_gpu(self):
        assert default_heuristic("high") == "gpu"

    def test_low_and_medium_prefer_cpu(self):
        assert default_heuristic("low") == "cpu"
        assert default_heuristic("medium") == "cpu"


class TestDeviceRegistrySelection:
    def test_cpu_only_always_selects_cpu(self):
        registry = DeviceRegistry(cpu_backend=FakeBackend("cpu"))
        assert registry.select("high") == "cpu"  # no gpu configured at all

    def test_high_complexity_routes_to_gpu_when_available(self):
        registry = DeviceRegistry(
            cpu_backend=FakeBackend("cpu"), gpu_backend=FakeBackend("gpu")
        )
        text, device, degraded = registry.complete("hi", task_complexity="high")
        assert device == "gpu"
        assert degraded is False
        assert text == "gpu:hi"

    def test_low_complexity_routes_to_cpu_even_with_gpu_available(self):
        registry = DeviceRegistry(
            cpu_backend=FakeBackend("cpu"), gpu_backend=FakeBackend("gpu")
        )
        text, device, degraded = registry.complete("hi", task_complexity="low")
        assert device == "cpu"
        assert text == "cpu:hi"


class TestCircuitBreaker:
    def test_gpu_failure_falls_back_to_cpu_with_degraded_flag(self):
        gpu = FakeBackend("gpu", fail=True)
        cpu = FakeBackend("cpu")
        registry = DeviceRegistry(cpu_backend=cpu, gpu_backend=gpu)

        text, device, degraded = registry.complete("hi", task_complexity="high")

        assert device == "cpu"
        assert degraded is True
        assert text == "cpu:hi"
        assert gpu.calls == 1  # it was tried, not skipped

    def test_gpu_stays_unhealthy_for_cooldown_not_retried_every_request(self):
        gpu = FakeBackend("gpu", fail=True)
        cpu = FakeBackend("cpu")
        registry = DeviceRegistry(cpu_backend=cpu, gpu_backend=gpu)

        registry.complete("first", task_complexity="high")   # trips breaker
        registry.complete("second", task_complexity="high")  # should skip gpu entirely
        registry.complete("third", task_complexity="high")

        # Only the first request should have actually hit the gpu backend —
        # the breaker should prevent hammering a known-down backend.
        assert gpu.calls == 1
        assert cpu.calls == 3

    def test_cpu_failure_propagates_no_fallback_below_cpu(self):
        cpu = FakeBackend("cpu", fail=True)
        registry = DeviceRegistry(cpu_backend=cpu)
        with pytest.raises(RuntimeError):
            registry.complete("hi", task_complexity="low")


class TestStreamingLimitation:
    def test_streaming_always_uses_cpu_even_at_high_complexity(self):
        """Documented Phase 1 limitation: Router's HTTP mode (gpu) doesn't
        support streaming yet, so streaming must never be routed to gpu —
        see device_registry.py's complete_stream docstring."""
        gpu = FakeBackend("gpu")
        cpu = FakeBackend("cpu")
        registry = DeviceRegistry(cpu_backend=cpu, gpu_backend=gpu)

        chunks = list(registry.complete_stream("hi", task_complexity="high"))

        assert chunks == ["cpu:hi"]
        assert gpu.calls == 0
