# System Design Spec

**Status:** Phase 1 approved for implementation. Phases 2–5 drafted below, pending confirmation before any work starts.
**Owners:** Zafir (ORIAN) · Taitilchheda (CORTEX) · joint (shared contract, cross-phase decisions)
**Reference:** `orian_cortex_feature.txt` — full component inventory, connectivity map, SLOs.

---

## 1. Problem

ORIAN is a from-scratch, CPU-only LLM serving system — a NumPy transformer engine behind a gateway with rate limiting, two-level caching, and drift monitoring, exposed through an OpenAI-compatible proxy. CORTEX is a multi-agent coding assistant — a dashboard over a FastAPI backend that runs an architect→coder build pipeline, role-routed chat, and an aider-based refactor mode, currently backed entirely by a local Ollama daemon.

This spec covers making ORIAN the inference backend for CORTEX end-to-end, across five phases, ending in a real research submission.

## 2. Overall goals

- CORTEX's traffic — all of it, including aider by Phase 2 — runs through ORIAN, on CPU and GPU.
- Zero UX regression at every phase.
- Every phase's telemetry is real, logged, and reproducible — nothing retrofitted at the end.
- Both systems stay independently runnable throughout.

## 3. Alternatives considered (Phase 1 integration approach)

| Approach | Description | Trade-off |
|---|---|---|
| A — Drop-in backend swap | CORTEX points its Ollama client at ORIAN's existing endpoint, unchanged | No field for agent/task metadata — later phases have nothing to learn from until retrofitted |
| **B — Rich metadata contract (chosen)** | Extend ORIAN's schema with optional `orian_meta`/`orian_debug`; CORTEX populates from day one | Larger Phase 1 lift, real signal from request one |
| C — Sidecar router service | A third service owns the contract and routing | Cleanest separation, but a third codebase to keep in sync |

---

## PHASE 1 — Foundation

**Goals:** CORTEX's chat, build, and quick-commit-message traffic routes through ORIAN instead of Ollama. Agent-aware telemetry (`agent_type`, `task_complexity`) captured from day one.

**Non-goals:** aider path (Phase 2) · learned routing (Phase 4) · benchmarking/ablations (Phase 5) · multi-node HA or proxy auth (not needed while localhost-only).

**Design:**
- **Contract (shared).** `orian_meta` on requests: `agent_type`, `task_complexity`, `latency_budget_ms`, `session_id`, `priority`. All optional, defaulting to `unknown`/`medium` for plain OpenAI clients. `orian_debug` on responses: `device`, `cache_hit`, `latency_ms`, `queue_wait_ms`.
- **Streaming (ORIAN side, done).** `/v1/chat/completions` now reads `request.stream` and returns OpenAI-style SSE, matching CORTEX's own `/v1/chat/completions` output shape exactly. Implemented via `Engine.generate_stream()` (running-prefix redecode, so multi-byte UTF-8 output isn't corrupted at token boundaries — see code comments), `Router.complete_stream()`, and `LLMGate.complete_stream()`.
- **Device Registry (ORIAN side).** Replaces the current single-fixed-backend `Router` with named backends: `cpu` (existing `orian_infer.Engine`, unchanged) and `gpu` (llama.cpp GPU offload via `llama-server`'s OpenAI-compatible endpoint — reuses `Router`'s existing HTTP-mode code path, no new execution-engine code required on ORIAN's side). Selection is a fixed `task_complexity` heuristic, not learned.
- **ORIAN client shim (CORTEX side).** Wraps both Ollama call shapes (`/api/chat` messages-list, `/api/generate` raw-prompt) into ORIAN's schema, tagging `agent_type` from each call site's existing `get_model_for_role()` value.
- **Fallback (CORTEX side).** On ORIAN 5xx/unreachable, the shim falls back to direct Ollama behind a feature flag — resilience now, doubles as the A/B mechanism Phase 5 needs.
- **Dashboard (ORIAN side).** Extended to break down `/v1/metrics` by `agent_type`.

**Acceptance:** all 3 non-aider Ollama call sites route through ORIAN · CORTEX's SSE output is structurally identical regardless of backend · all 28 existing CORTEX routes pass a smoke test · Ollama fallback verified · dashboard shows live per-`agent_type` breakdown · both repos still run standalone.

**Blocking decisions — resolved:** GPU runtime = llama.cpp GPU offload. Repo structure = single repo, ORIAN and CORTEX as independent subprojects + a thin integration layer, usable separately or together (see `implementation.md`). Still open: exact GPU deployment host/network path (depends on Taitilchheda's hardware — resolve at Task 3), first-draft `task_complexity` heuristic mapping.

**Risks:** streaming SSE shape mismatch is the highest-risk single item (mitigated — tested against a fake backend, real-model test still pending real weights). GPU engine has zero prior test coverage — budget real time.

---

## PHASE 2 — Optimization & Aider Integration

**Goals:** bring the aider path into scope; tune cache thresholds against real CORTEX traffic (not assumed values); apply speculative decoding where Phase 1's real telemetry shows it helps; investigate batching CORTEX's per-file `coder_phase` calls.

**Non-goals:** still the fixed heuristic from Phase 1 — learned routing is Phase 4.

**Design:**
- `aider` talks to Ollama via its own LiteLLM provider layer, entirely outside CORTEX's Python — redirecting it is `aider`'s own OpenAI-compatible provider config (base URL + model), not a CORTEX code change.
- Cache threshold tuning and speculative-decoding role selection are **not decided in this spec** — they're read off Phase 1's real `orian_debug` data once it exists. Deciding them now would be guessing; that's what Phase 1's telemetry is for.
- Batching: CORTEX's `coder_phase` already issues N sequential per-file calls — check whether `orian_infer`'s existing batching support can take a plan's files as one batch instead of N requests, before writing anything new.

**Acceptance:** aider calls visibly route through ORIAN (`orian_debug` populated) · at least one cache-threshold change ships with a measured hit-rate delta, not a guessed one · speculative decoding enabled for at least one role with a measured latency delta.

---

## PHASE 3 — Agent Awareness

**Goals:** turn CORTEX's existing feedback signal and ORIAN's existing debug telemetry into a real training dataset; refine the `task_complexity` heuristic using actual prompt-shape data instead of Phase 1's first guess.

**Design:**
- No new collection mechanism. CORTEX already has a working `/sessions/{id}/feedback` (thumbs up/down, persisted) and ORIAN already emits `orian_debug` per request, both keyed by `session_id` since Phase 1. Phase 3's entire job is joining these two existing streams into a labeled `(context → outcome)` dataset — not building new instrumentation.
- Evaluate whether `run_chat`'s up-to-40-turn history needs to go to ORIAN in full on every call, or whether truncation/summarization helps without hurting quality — measured, not assumed.

**Acceptance:** a queryable labeled dataset exists and is reproducible from logged sessions · a `task_complexity` heuristic v2 is evaluated against v1 on held-out data, with the evaluation methodology written down before results are — methodology TBD here on purpose, since it depends on what Phase 1/2's real traffic actually looks like.

---

## PHASE 4 — Adaptive Routing

**Goals:** replace the fixed heuristic with a policy learned from Phase 3's dataset.

**Non-goals:** ablations/energy work (Phase 5).

**Design:**
- The multi-objective function (latency vs. quality vs. cost, and their weighting) is a **blocking open decision for this phase** — not defined here. It needs its own short design note once Phase 3's data exists to ground the trade-off in real numbers, not guesses made now.
- A/B mechanism: reuse Phase 1's fallback-flag infrastructure to run learned vs. heuristic routing side by side on live traffic — no new infra needed.

**Acceptance:** learned policy beats the fixed heuristic on the defined objective, measured via the A/B split · policy can be rolled back instantly via the existing fallback flag if it regresses.

---

## PHASE 5 — Research Validation

**Goals:** ablations, energy measurement, a reproducible results section, a paper draft.

**Design:**
- Ablations: heuristic vs. learned vs. random vs. always-CPU vs. always-GPU, on identical CORTEX workloads.
- Energy measurement needs actual measurement hardware/tooling — **not specified here**, this is an open item to resolve before Phase 5 starts, not a methodology to invent now.
- Reproducibility is not retrofitted here — it's why Phase 1 onward logs configs/seeds. Phase 5 consumes that log, it doesn't create it late.

**Acceptance:** every ablation result is reproducible from a logged config · paper's results section is grounded in Phases 1–4's real telemetry, not projected numbers.

---

## SLOs (targets, not measurements — nothing benchmarked yet)

- L1 cache hit: p50 < 50ms · L2 cache hit: p50 < 150ms
- CPU inference miss: p50 = ORIAN's existing measured CPU baseline (pull from `benchmarks/`, don't invent a figure)
- GPU inference miss: target 3–10x CPU — wide on purpose, narrows after Phase 1's GPU engine is real
- Streaming first-token latency: p50 < 500ms, both devices
- 100% of CORTEX's 28 routes behave identically regardless of backend
