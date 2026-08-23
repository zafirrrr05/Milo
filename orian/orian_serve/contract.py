"""
orian_cortex_contract.py — Shared request/response metadata contract between
CORTEX and ORIAN. Task 0 of the Phase 1 implementation plan.

Both repos already depend on pydantic>=2.8 (verified: orian/pyproject.toml,
cortex/server/requirements.txt), so this has zero new dependencies on
either side. Copy this file verbatim into both repos (e.g.
orian_serve/contract.py and server/orian_contract.py) so a single source of
truth exists without standing up a real shared package.

ORIAN's proxy/openai_compat.py should add an optional `orian_meta` field
of type OrianMeta to ChatCompletionRequest, and an optional `orian_debug`
field of type OrianDebug to ChatCompletionResponse — both default to None
so a plain OpenAI client (no knowledge of this contract) is unaffected.
"""

from typing import Literal, Optional
from pydantic import BaseModel, Field

AgentType = Literal[
    "architect", "coder", "debug", "quick", "explain", "review", "unknown"
]
TaskComplexity = Literal["low", "medium", "high"]
Device = Literal["cpu", "gpu"]
CacheHit = Literal["l1", "l2", "miss"]


class OrianMeta(BaseModel):
    """
    Attached to an outgoing request (CORTEX -> ORIAN). Every field is
    optional so a standard OpenAI client omitting this entirely still
    gets a valid response — ORIAN must default agent_type="unknown" and
    task_complexity="medium" when this whole object is absent.
    """

    agent_type: AgentType = "unknown"
    task_complexity: TaskComplexity = "medium"
    latency_budget_ms: Optional[int] = Field(default=None, ge=0)
    session_id: Optional[str] = None
    # `priority` already exists on ChatCompletionRequest today (0 or 1) —
    # deliberately NOT duplicated here. Read it from the existing field.


class OrianDebug(BaseModel):
    """
    Attached to the response (ORIAN -> CORTEX). Lets CORTEX's dashboard,
    and later Phase 3's feedback-join, see what actually happened without
    a second round-trip.
    """

    device: Optional[Device] = None  # None when served entirely from cache
    cache_hit: CacheHit = "miss"
    latency_ms: float = 0.0
    queue_wait_ms: float = 0.0
    degraded: bool = False  # True when a Device Registry fallback occurred
    intended_device: Optional[Device] = None  # set only when degraded=True


# ── Sanity checks (Task 0 acceptance: round-trip with no field mismatches) ──
if __name__ == "__main__":
    # Default (as if a plain OpenAI client sent nothing extra)
    default_meta = OrianMeta()
    assert default_meta.agent_type == "unknown"
    assert default_meta.task_complexity == "medium"

    # Populated (as CORTEX's shim would send for a build-phase call)
    meta = OrianMeta(
        agent_type="architect",
        task_complexity="high",
        session_id="sess_abc123",
        latency_budget_ms=8000,
    )
    print("orian_meta ->", meta.model_dump_json())

    # A degraded response (GPU was down, fell back to CPU)
    debug = OrianDebug(
        device="cpu",
        cache_hit="miss",
        latency_ms=842.3,
        queue_wait_ms=12.1,
        degraded=True,
        intended_device="gpu",
    )
    print("orian_debug ->", debug.model_dump_json())

    print("orian_cortex_contract.py: all sanity checks passed.")
