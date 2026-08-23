"""
LLMgate.py — Public LLMGate class: the unified entry point for Orian Serve.

Wires together:
  Rate Limiter → L1 Exact Cache → L2 Semantic Cache → Backend → Analytics → Drift Monitor

Works in two modes:
  1. Library: from orian_serve import LLMGate; gate = LLMGate(backend=engine)
  2. Proxy:   via orian_serve.proxy.server (OpenAI-compatible HTTP server)
"""

import time
from orian_serve.cache.exact_cache import ExactCache
from orian_serve.cache.semantic_cache import SemanticCache
from orian_serve.cache.analytics import CacheAnalytics
from orian_serve.rate_limiter.priority_lanes import PriorityLanes
from orian_serve.rate_limiter.system_monitor import SystemMonitor
from orian_serve.drift.monitor import DriftMonitor
from orian_serve.proxy.router import Router
from orian_serve.proxy.device_registry import DeviceRegistry


class LLMGate:
    """
    Production LLM gateway with caching, rate limiting, and drift monitoring.

    Quickstart (library mode):
        from orian_serve import LLMGate
        from orian_infer import Engine

        engine = Engine(model="gpt2", quantize=True)
        gate = LLMGate(backend=engine)
        response = gate.complete("What is the capital of France?")

    Quickstart (wrapping any OpenAI API):
        gate = LLMGate(backend="https://api.openai.com")
        response = gate.complete("Explain transformers.")

    GPU backend (optional — cpu-only if omitted, unchanged from before):
        gate = LLMGate(backend=engine, gpu_backend="http://localhost:8081")
    """

    def __init__(
        self,
        backend: "Engine | str",
        gpu_backend: "str | None" = None,
        cache_threshold: float = 0.92,
        cache_max_size: int = 5000,
        cache_ttl_seconds: float = 3600.0,
        rate_limit_capacity: float = 100.0,
        rate_limit_refill: float = 10.0,
        drift_monitoring: bool = True,
        drift_window_size: int = 200,
        model_name: str = "gpt2",
        start_system_monitor: bool = True,
    ) -> None:
        """
        Args:
            backend:               Engine instance or upstream API URL (cpu path)
            gpu_backend:            Optional HTTP URL for a gpu backend (e.g. a
                                    local llama-server instance). None = cpu-only,
                                    identical behavior to before this existed.
            cache_threshold:       Cosine similarity threshold for L2 cache hits
            cache_max_size:        Max entries in semantic cache
            cache_ttl_seconds:     Cache entry TTL in seconds
            rate_limit_capacity:   Token bucket capacity
            rate_limit_refill:     Token bucket refill rate (tokens/sec)
            drift_monitoring:      Enable background drift detection
            drift_window_size:     Rolling window size for drift stats
            model_name:            Model label used in responses
            start_system_monitor:  Start adaptive system load monitor
        """
        self.model_name = model_name

        # ── Device Registry (cpu required, gpu optional) ──────────────────────
        cpu_router = Router(backend=backend, model=model_name)
        gpu_router = Router(backend=gpu_backend, model=model_name) if gpu_backend else None
        self._devices = DeviceRegistry(cpu_backend=cpu_router, gpu_backend=gpu_router)

        # ── Cache layers ────────────────────────────────────────────────────
        self._l1 = ExactCache(max_size=cache_max_size, ttl_seconds=cache_ttl_seconds)
        self._l2 = SemanticCache(
            threshold=cache_threshold,
            max_size=cache_max_size,
            ttl_seconds=cache_ttl_seconds,
        )
        self._analytics = CacheAnalytics()

        # ── Rate limiter ─────────────────────────────────────────────────────
        self._lanes = PriorityLanes(
            base_capacity=rate_limit_capacity,
            base_refill_rate=rate_limit_refill,
        )

        # ── System monitor ───────────────────────────────────────────────────
        self._sys_monitor: SystemMonitor | None = None
        if start_system_monitor:
            self._sys_monitor = SystemMonitor(self._lanes)
            self._sys_monitor.start()

        # ── Drift monitor ────────────────────────────────────────────────────
        self._drift_monitor: DriftMonitor | None = None
        if drift_monitoring:
            self._drift_monitor = DriftMonitor(window_size=drift_window_size)
            self._drift_monitor.start()

        self._total_requests = 0
        self._total_cache_hits = 0
        self._agent_stats: dict[str, dict] = {}  # agent_type -> {count, total_latency_ms}

    # ── Public API ─────────────────────────────────────────────────────────────

    def complete(
        self,
        prompt: str,
        max_tokens: int = 100,
        high_priority: bool = False,
        task_complexity: str = "medium",
        agent_type: str = "unknown",
    ) -> str:
        """Same as complete_with_debug(), returning just the text — unchanged
        signature/behavior for existing callers that don't need orian_debug."""
        text, _debug = self.complete_with_debug(
            prompt, max_tokens=max_tokens, high_priority=high_priority,
            task_complexity=task_complexity, agent_type=agent_type,
        )
        return text

    def complete_with_debug(
        self,
        prompt: str,
        max_tokens: int = 100,
        high_priority: bool = False,
        task_complexity: str = "medium",
        agent_type: str = "unknown",
    ) -> tuple[str, dict]:
        """
        Generate a completion, routing through cache, rate limiter, and the
        cpu/gpu Device Registry. Returns (text, debug) where debug matches
        the orian_debug contract fields (see orian_serve/contract.py).
        agent_type is used only for the dashboard breakdown (Task 5) — it
        doesn't affect routing (task_complexity does that).

        Raises:
            RuntimeError: If rate limited.
        """
        self._total_requests += 1
        t_start = time.monotonic()

        if not self._lanes.consume_for_prompt(prompt, max_tokens, high_priority):
            raise RuntimeError("Rate limit exceeded. Please retry after a moment.")

        cached = self._l1.get(prompt)
        if cached is not None:
            self._analytics.record_l1_hit(latency_saved_ms=500.0)
            self._total_cache_hits += 1
            self._record_agent_stat(agent_type, t_start)
            return cached, self._debug(None, "l1", t_start, False)

        self._analytics.record_l1_miss()

        cached = self._l2.get(prompt)
        if cached is not None:
            self._l1.set(prompt, cached)
            self._analytics.record_l2_hit(latency_saved_ms=500.0)
            self._total_cache_hits += 1
            self._record_agent_stat(agent_type, t_start)
            return cached, self._debug(None, "l2", t_start, False)

        self._analytics.record_l2_miss()

        response, device, degraded = self._devices.complete(
            prompt, max_tokens=max_tokens, task_complexity=task_complexity,
        )

        self._l1.set(prompt, response)
        self._l2.set(prompt, response)

        if self._drift_monitor is not None:
            token_ids = [ord(c) % 1000 for c in prompt[:50]]
            self._drift_monitor.record_request(token_ids=token_ids)

        self._record_agent_stat(agent_type, t_start)
        return response, self._debug(device, "miss", t_start, degraded)

    def _record_agent_stat(self, agent_type: str, t_start: float) -> None:
        latency_ms = (time.monotonic() - t_start) * 1000
        stat = self._agent_stats.setdefault(agent_type, {"count": 0, "total_latency_ms": 0.0})
        stat["count"] += 1
        stat["total_latency_ms"] += latency_ms

    def agent_breakdown(self) -> dict:
        """Per-agent_type {count, avg_latency_ms} — Task 5's dashboard data."""
        return {
            agent_type: {
                "count": stat["count"],
                "avg_latency_ms": stat["total_latency_ms"] / stat["count"],
            }
            for agent_type, stat in self._agent_stats.items()
        }

    @staticmethod
    def _debug(device, cache_hit, t_start, degraded) -> dict:
        return {
            "device": device,
            "cache_hit": cache_hit,
            "latency_ms": (time.monotonic() - t_start) * 1000,
            "queue_wait_ms": 0.0,  # PriorityLanes doesn't track queue wait yet
            "degraded": degraded,
            "intended_device": "gpu" if degraded else None,
        }

    def complete_stream(
        self,
        prompt: str,
        max_tokens: int = 100,
        high_priority: bool = False,
        task_complexity: str = "medium",
    ):
        """
        Streaming counterpart to complete(). Same rate-limit + cache pipeline
        as complete(): on a cache hit, yields the cached text as a single
        chunk (nothing to stream token-by-token — it's already fully known);
        on a miss, streams from the Device Registry (cpu-only for streaming
        in Phase 1 — see device_registry.py) and writes the accumulated
        result into both caches afterward, exactly as complete() does.

        Raises:
            RuntimeError: If rate limited.
        """
        self._total_requests += 1

        if not self._lanes.consume_for_prompt(prompt, max_tokens, high_priority):
            raise RuntimeError("Rate limit exceeded. Please retry after a moment.")

        cached = self._l1.get(prompt)
        if cached is not None:
            self._analytics.record_l1_hit(latency_saved_ms=500.0)
            self._total_cache_hits += 1
            yield cached
            return

        self._analytics.record_l1_miss()

        cached = self._l2.get(prompt)
        if cached is not None:
            self._l1.set(prompt, cached)
            self._analytics.record_l2_hit(latency_saved_ms=500.0)
            self._total_cache_hits += 1
            yield cached
            return

        self._analytics.record_l2_miss()

        chunks: list[str] = []
        for delta in self._devices.complete_stream(
            prompt, max_tokens=max_tokens, task_complexity=task_complexity,
        ):
            chunks.append(delta)
            yield delta

        full_response = "".join(chunks)
        self._l1.set(prompt, full_response)
        self._l2.set(prompt, full_response)

        if self._drift_monitor is not None:
            token_ids = [ord(c) % 1000 for c in prompt[:50]]
            self._drift_monitor.record_request(token_ids=token_ids)

    def metrics(self) -> dict:
        """Return current metrics dict (for dashboard and /v1/metrics endpoint)."""
        cache_report = self._analytics.report()
        sys_metrics = self._sys_monitor.get_metrics() if self._sys_monitor else {}
        drift_status = self._drift_monitor.get_status() if self._drift_monitor else "ok"

        return {
            "cache": cache_report,
            "system": sys_metrics,
            "drift_status": drift_status,
            "total_requests": self._total_requests,
            "total_cache_hits": self._total_cache_hits,
            "overall_hit_rate": (
                self._total_cache_hits / self._total_requests
                if self._total_requests > 0 else 0.0
            ),
            "agent_breakdown": self.agent_breakdown(),
        }

    def as_middleware(self) -> "OriGate":
        """Return a FastAPI middleware wrapping this gate. Requires fastapi."""
        try:
            from orian_serve.middleware.gate import OriGate
            return OriGate
        except ImportError:
            raise ImportError(
                "FastAPI is required for middleware mode. "
                "Install with: pip install fastapi uvicorn"
            )

    def stop(self) -> None:
        """Clean up background threads."""
        if self._sys_monitor:
            self._sys_monitor.stop()
        if self._drift_monitor:
            self._drift_monitor.stop()
        for backend in self._devices._backends.values():
            backend.close()
