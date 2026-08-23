"""
device_registry.py — Picks a backend (cpu | gpu) per request and falls back
cleanly when gpu is unhealthy.

Task 3 (registry + heuristic) and Task 4 (circuit breaker) from
implementation.md, combined — the breaker is a few lines once the registry
exists, splitting them into two files would be pure ceremony.

Reuses Router as-is for both backends: cpu wraps a local orian_infer.Engine
(Router "engine" mode), gpu wraps an HTTP call to a local llama-server
instance (Router "http" mode) — llama-server speaks the same
/v1/chat/completions shape Router's HTTP mode already expects, so no new
execution-engine code was needed for the gpu path (see spec.md §Phase 1).
"""

import time
from typing import Optional

from orian_serve.proxy.router import Router

GPU_COOLDOWN_SECONDS = 30.0


def default_heuristic(task_complexity: str) -> str:
    """task_complexity -> device. 'high' prefers gpu; everything else cpu."""
    return "gpu" if task_complexity == "high" else "cpu"


class DeviceRegistry:
    """
    Usage:
        registry = DeviceRegistry(cpu_backend=Router(engine))
        registry = DeviceRegistry(cpu_backend=Router(engine),
                                   gpu_backend=Router("http://localhost:8081"))

        text, device, degraded = registry.complete(prompt, max_tokens, "high")
    """

    def __init__(
        self,
        cpu_backend: Router,
        gpu_backend: Optional[Router] = None,
        heuristic=default_heuristic,
    ) -> None:
        self._backends = {"cpu": cpu_backend}
        if gpu_backend is not None:
            self._backends["gpu"] = gpu_backend
        self._heuristic = heuristic
        self._gpu_unhealthy_until = 0.0

    def _gpu_available(self) -> bool:
        return "gpu" in self._backends and time.monotonic() >= self._gpu_unhealthy_until

    def _mark_gpu_unhealthy(self) -> None:
        self._gpu_unhealthy_until = time.monotonic() + GPU_COOLDOWN_SECONDS

    def select(self, task_complexity: str = "medium") -> str:
        """Which device WOULD handle this request right now."""
        wanted = self._heuristic(task_complexity)
        if wanted == "gpu" and not self._gpu_available():
            return "cpu"
        return wanted

    def complete(self, prompt: str, max_tokens: int = 100, task_complexity: str = "medium"):
        """Returns (text, device_used, degraded)."""
        device = self.select(task_complexity)
        try:
            text = self._backends[device].complete(prompt, max_tokens=max_tokens)
            return text, device, False
        except Exception:
            if device == "gpu":
                self._mark_gpu_unhealthy()
                text = self._backends["cpu"].complete(prompt, max_tokens=max_tokens)
                return text, "cpu", True
            raise

    def complete_stream(self, prompt: str, max_tokens: int = 100, task_complexity: str = "medium"):
        """
        Streaming counterpart. HONEST LIMITATION: Router's HTTP mode (used
        for the gpu backend, talking to llama-server) does not implement
        streaming yet — it raises NotImplementedError by design (see
        router.py). Treating that as a circuit-breaker "gpu is down" trip
        would be misleading, since it isn't a failure, it's a missing
        feature. So for Phase 1: ALL streaming requests go to cpu, regardless
        of task_complexity. Non-streaming requests still use gpu normally via
        complete() above. Wiring real SSE proxying through to llama-server is
        real follow-up work, not done here — tracked, not hidden.
        """
        yield from self._backends["cpu"].complete_stream(prompt, max_tokens=max_tokens)

