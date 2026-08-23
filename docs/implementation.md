# Implementation Plan — All Phases

Prerequisite: `spec.md` approved. Nothing beyond Task 2 is built. Waiting on confirmation to start Task 1 / Task 6.

---

## PHASE 1 — Foundation

### Sync point

**Task 0 — Define the shared contract**
Owner: joint · Depends on: nothing · Blocks: everything below
Write the `orian_meta`/`orian_debug` schema as a small module both sides import — draft delivered as `orian_cortex_contract.py` (Pydantic, zero new dependencies on either side). Both repos copy this file in verbatim rather than depending on a real shared package.
Acceptance: the schema round-trips through a real `orian_serve` request and a real CORTEX call site in a throwaway script, with no field-name or type mismatches.

**Task 0.5 — Resolve the blocking open decisions**
Owner: joint (needs Taitilchheda's input on hardware/network) · Depends on: nothing · Blocks: T3, T6
Four decisions: GPU runtime (**resolved: llama.cpp GPU offload**, reusing `Router`'s existing HTTP-mode path via `llama-server`'s OpenAI-compatible endpoint), GPU deployment topology (still open — in-process vs. networked, depends on Taitilchheda's actual hardware), where `orian_serve` runs relative to CORTEX (still open), and a first-draft `task_complexity` heuristic (still open — needs a first guess at which `agent_type`/prompt shapes count as low/medium/high before Task 3 can implement a selection policy).
Acceptance: `spec.md`'s open-decisions list has nothing left unresolved.

### Zafir's track — ORIAN

**Task 1 — Extend proxy schemas**
Depends on: T0
Add `orian_meta` (request) and `orian_debug` (response) as optional fields to `orian_serve/proxy/openai_compat.py`, using Task 0's shared definitions. Confirm a plain OpenAI-shaped request (no `orian_meta` at all) still works exactly as before — this is the compatibility guarantee the whole contract depends on.
Acceptance: existing ORIAN test suite (`tests/serve/`) still passes; a request with `orian_meta` populated returns `orian_debug` in the response; a request without it gets sensible defaults (`agent_type="unknown"`, `task_complexity="medium"`).

**Task 2 — Streaming support in `proxy/server.py`** ✅ DONE
Read `request.stream`; when true, return `StreamingResponse` in OpenAI SSE format instead of one JSON object. Implemented via three new pieces: `Engine.generate_stream()` (a generator mirroring `_generate_greedy`'s exact decode loop, but re-decoding the running token prefix each step — not just the newest token — because `BPETokenizer.decode()` can corrupt multi-byte UTF-8 output if decoded one token at a time), `Router.complete_stream()` (engine-mode only for Phase 1), and `LLMGate.complete_stream()` (same cache/rate-limit/drift pipeline as `complete()`, streaming on cache miss, yielding the cached string as one chunk on a hit).
Acceptance: tested against a fake backend — SSE chunk format, `[DONE]` termination, cache-hit-as-single-chunk, and non-streaming-path-unchanged all verified. Real-model test still pending (no GPT-2 weights reachable from this sandbox).

**Task 3 — Device Registry**
Depends on: T0.5 (topology + heuristic), T1
Replace `proxy/router.py`'s single-fixed-backend `Router` with a registry over named backends: `cpu` (wraps the existing `orian_infer.Engine`, internals untouched) and `gpu` (a `Router` instance in HTTP-mode pointed at a local `llama-server` instance — no new execution-engine code needed, `Router`'s HTTP-mode already proxies to any OpenAI-compatible upstream). Implement the fixed `task_complexity → backend` heuristic from Task 0.5 as the selection policy.
Acceptance: a request tagged `task_complexity: "high"` is observably served by the gpu backend (via `orian_debug.device`), `"low"`/`"medium"` by cpu.

**Task 4 — Circuit breaker**
Depends on: T3
When the gpu backend (the `llama-server` HTTP call) times out or refuses connection, fall back to the cpu backend for that request and mark gpu unhealthy for a cooldown window, rather than retrying every subsequent request against a backend that's down.
Acceptance: killing `llama-server` mid-session causes subsequent high-complexity requests to serve from CPU with `orian_debug.degraded: true`, without repeated multi-second timeouts per request.

**Task 5 — Dashboard breakdown by `agent_type`**
Depends on: T1
Extend `orian_serve/dashboard/metrics_store.py` / `ui.py` to aggregate and display `orian_meta.agent_type` alongside the existing cache/system metrics it already tracks.
Acceptance: the dashboard shows separate request counts and latency for at least two distinct `agent_type` values from real traffic.

### Taitilchheda's track — CORTEX

**Task 6 — ORIAN client shim**
Depends on: T0, T2
New module wrapping both existing Ollama call shapes into ORIAN's schema: messages-list calls (`run_chat`, `openai_chat_completion`) pass through close to as-is; raw-prompt calls (`_git_auto_commit`, `architect_phase`, `_generate_file_content`) get wrapped as a single `{role: "user", content: prompt}` message. Populates `orian_meta.agent_type` from each call site's existing `get_model_for_role()` value — this costs nothing extra since every call site already resolves that value today.
Acceptance: the shim, called directly in isolation (not yet wired into `orchestrator.py`), produces correct ORIAN requests for both call shapes and correctly unwraps both streaming and non-streaming responses.

**Task 7 — Swap the three non-aider call sites**
Depends on: T6
Replace the `httpx` calls to `OLLAMA_BASE` in `run_chat`, `openai_chat_completion`, `_git_auto_commit`, `architect_phase`, and `_generate_file_content` with calls through the Task 6 shim.
Acceptance: existing chat, build, and commit-message flows work end-to-end against ORIAN with no visible behavior change in the dashboard UI.

**Task 8 — Tag `agent_type` per call site**
Bundled with Task 7 — each call site already resolves its role via `get_model_for_role(role)`; pass that same value through to the shim as `orian_meta.agent_type`.
Acceptance: ORIAN's dashboard (Task 5) shows traffic correctly attributed per role.

**Task 9 — Ollama fallback feature flag**
Depends on: T6
In the shim: on ORIAN timeout/connection-refused/5xx, fall back to the original direct-Ollama call for that request. Gate behind a config flag, default on.
Acceptance: stopping the ORIAN process mid-session does not interrupt CORTEX's chat or build functionality — requests silently continue via Ollama.

### Joint

**Task 10 — End-to-end integration test**
Depends on: T1, T2, T3, T6, T7, T9
Run a full chat session and a full build session against the real merged system (both services running, ORIAN as backend). Verify streaming output, file generation, commit messages, and cache hits all behave as before.
Acceptance: no behavioral difference from a baseline session recorded against Ollama directly, other than latency/routing.

**Task 11 — Phase 1 sign-off**
Depends on: T10
Walk every item in `spec.md`'s Phase 1 acceptance criteria and confirm each one explicitly.

---

## PHASE 2 — Optimization & Aider Integration
*(depends on: Task 11)*

**Task 12 — Redirect `aider` to ORIAN**
Owner: Taitilchheda
`run_aider()` spawns `aider` as a subprocess with `--model ollama/<model>`; aider resolves that through its own LiteLLM provider layer straight to Ollama — no CORTEX Python code sits in this path today. Redirecting it means pointing aider at an OpenAI-compatible provider instead: change the model flag/env vars LiteLLM reads (`OPENAI_API_BASE` pointed at ORIAN, model name adjusted accordingly) so aider's requests land on ORIAN's `/v1/chat/completions`. Needs testing that aider's file-edit instruction format still parses correctly against ORIAN's responses — this is the one integration point that isn't just a schema swap.
Acceptance: an aider-driven refactor session completes successfully with `orian_debug` populated on its calls, proving it went through ORIAN.

**Task 13 — Tune cache thresholds against real traffic**
Owner: Zafir · Depends on: T11
`orian_serve`'s L2 semantic cache uses a cosine-similarity threshold (default 0.92), untouched through Phase 1. Once real traffic exists, measure hit/miss precision per `agent_type` — build-plan prompts likely repeat more than open-ended chat — and adjust the threshold (possibly per-`agent_type` rather than one global value) based on measured results, not intuition. A false cache hit (stale/wrong-context response) is worse than a miss, so precision matters more than raw hit rate here.
Acceptance: at least one threshold change ships with a measured before/after hit-rate/precision comparison from real traffic.

**Task 14 — Roll out speculative decoding**
Owner: Zafir · Depends on: T13
ORIAN already has a working speculative decoder (gpt2 drafting for gpt2-medium/tinyllama). Once Task 13's data shows which `agent_type`s are latency-sensitive and high-volume (candidates: "quick", "explain"), enable it for those specifically and measure the actual latency delta against non-speculative decoding on equivalent prompts.
Acceptance: at least one `agent_type` runs with speculative decoding enabled, backed by a measured latency comparison.

**Task 15 — Investigate batching `coder_phase`'s calls**
Owner: joint · Depends on: T11
`coder_phase` issues one raw-prompt call per file in a build plan — a 5-file plan is 5 sequential requests. Check whether `orian_infer`'s existing batching support can process a plan's per-file prompts as one batch instead, which would require Task 7's call pattern on the CORTEX side to collect and submit them together rather than one at a time.
Acceptance: a documented conclusion (batch it, or don't) backed by a measured throughput comparison — "not worth it" is a valid, documented outcome here.

**Task 16 — Phase 2 sign-off**
Owner: joint · Depends on: T12–T15
Confirm aider routes through ORIAN, cache tuning is measured not guessed, and the batching investigation has a documented conclusion either way.

---

## PHASE 3 — Agent Awareness
*(depends on: Task 16)*

**Task 17 — Build the feedback/`orian_debug` join process**
Owner: joint · Depends on: T16
CORTEX's `events` table already stores `feedback` rows (`message_id`, up/down) per session. ORIAN's `orian_debug` (device, cache_hit, latency, plus `agent_type`/`task_complexity` from the request's `orian_meta`) is logged per call, also keyed by `session_id`. Write a join process correlating both by `session_id` (+ message/timestamp matching) into a labeled dataset: `(agent_type, task_complexity, device, cache_hit, latency) → (up|down)`. No new collection endpoints on either side — purely an ETL/join over data that already exists from Phase 1 onward.
Acceptance: a queryable dataset exists; re-running the join against the same source data is deterministic (same output every time), so it's trustworthy for training in Task 22.

**Task 18 — `task_complexity` heuristic v2**
Owner: Zafir · Depends on: T17
Phase 1's heuristic (Task 0.5) was a first guess. Using Task 17's dataset, check whether the guessed labels actually correlated with what happened — did "high"-labeled requests really need the bigger model, or was the label wrong for some `agent_type`s? Revise the mapping rules based on this evidence. Still a heuristic (learned routing is Phase 4), but now an evidence-based one.
Acceptance: every rule in v2 traces to a specific data point from Task 17's dataset; a documented count of how many historical requests would have routed differently under v2 vs. v1.

**Task 19 — Evaluate context/history truncation**
Owner: Taitilchheda · Depends on: T16
`run_chat` sends up to 40 turns of history on every call. Using Task 17's feedback data as the quality signal, measure whether truncating/summarizing history (e.g. at 10 or 20 turns) measurably hurts response quality, or whether full history is mostly unnecessary weight. This is a measurement task — only implement truncation if the data justifies it.
Acceptance: a written conclusion with supporting data, whether or not truncation ships as a result.

**Task 20 — Phase 3 sign-off**
Owner: joint · Depends on: T17–T19

---

## PHASE 4 — Adaptive Routing
*(depends on: Task 20)*

**Task 21 — Define the multi-objective function**
Owner: joint · Depends on: T20 · **Blocking** — nothing else in this phase starts without it
Write down, concretely, what "better routing" optimizes for: some weighted combination of latency, Task 17's up/down quality signal, and compute cost (CPU vs. GPU time). This has to be grounded in Phase 3's actual data — e.g. if CPU/GPU quality differences turn out negligible, weight latency higher; if GPU quality is meaningfully better for specific roles, weight quality higher there for those roles specifically.
Acceptance: a short design note stating the objective function and the reasoning behind its weights, citing specific Task 17 data points, not intuition.

**Task 22 — Train the learned routing policy**
Owner: Zafir · Depends on: T21
Using Task 17's labeled dataset and Task 21's objective function, train a routing policy. Starting point: the simplest model that can be meaningfully evaluated against the objective — a classifier or contextual bandit over `(agent_type, task_complexity, recent latency history) → device`, not full RL as a first attempt. Output is a drop-in replacement for Task 3's fixed heuristic inside the Device Registry.
Acceptance: offline evaluation on held-out Task 17 data beats the fixed heuristic on Task 21's objective.

**Task 23 — A/B rollout**
Owner: joint · Depends on: T22
Structurally reuse Task 9's fallback-flag pattern — a flag deciding which code path handles a request — but here the flag chooses learned-policy vs. fixed-heuristic routing rather than ORIAN-vs-Ollama. Run both on live traffic, split by session, and compare real outcomes against Task 21's objective (not just the offline evaluation from Task 22).
Acceptance: live A/B results showing the learned policy's real-world performance, plus a working instant rollback to the heuristic if it regresses.

**Task 24 — Phase 4 sign-off**
Owner: joint · Depends on: T21–T23

---

## PHASE 5 — Research Validation
*(depends on: Task 24)*

**Task 25 — Ablation suite**
Owner: joint · Depends on: T24
Run a fixed, repeatable, version-controlled set of CORTEX workloads (build + chat sessions — NOT live production traffic, which drifts) through 5 routing conditions: Task 22's learned policy, Task 3's fixed heuristic, random assignment, always-CPU, always-GPU. Record the same metrics (latency, quality signal, cost) for each condition.
Acceptance: a results table across all 5 conditions, with the workload set itself checked in so the ablation is re-runnable by someone else.

**Task 26 — Energy measurement**
Owner: open · tooling: open · Depends on: T24
Genuinely unresolved as of this plan: whether to measure power draw via hardware (a wall meter on Taitilchheda's GPU machine) or software estimation (`nvidia-smi`, RAPL), each with different accuracy/practicality trade-offs. This decision needs to be made when Phase 5 actually starts, with real constraints (available hardware, time) in view — not guessed now.
Acceptance: a measurement methodology is chosen and its accuracy/practicality trade-off is stated explicitly, before any numbers are collected.

**Task 27 — Compile results, write the paper**
Owner: joint · Depends on: T25, T26
Results section built directly from Task 25/26's logged, versioned data — no number in the paper that doesn't trace back to a specific run. Reproducibility section documents exactly how to re-run Task 25's ablation suite from the checked-in workload set plus the config/seed logging that's been running since Phase 1.
Acceptance: every number in the results section is traceable to a specific logged run.

**Task 28 — Final sign-off**
Owner: joint · Depends on: T27
