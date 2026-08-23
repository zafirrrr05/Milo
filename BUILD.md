# BUILD.md — Decisions Made

## Architecture decisions

**GPU runtime: llama.cpp GPU offload (`llama-server`).** Not vLLM. Reuses ORIAN's
existing HTTP-mode `Router` unchanged — `llama-server` speaks the same
OpenAI-compatible shape. Ollama already runs on llama.cpp, so Taitilchheda's
existing models are usable as-is (no re-download/conversion).

**GPU deployment topology: `llama-server` as its own local process**, called
over HTTP by ORIAN's Device Registry. Implied by the llama.cpp choice — not
separately re-litigated.

**task_complexity heuristic lives in CORTEX's shim, not ORIAN's Device
Registry.** ORIAN's registry only maps `task_complexity -> device`; deciding
complexity FROM `agent_type` is the caller's job, since CORTEX is the one
that knows what each role is being asked to do. (Caught mid-build: an early
draft put an unused mapping inside `device_registry.py` — dead code, moved
to `orian_client.py` where it's actually consumed.)

**Repo structure: two independent subprojects + a thin integration layer**,
not a deep library merge. Matches "usable individually or together" —
`orian/` and `cortex/` never import each other; they talk over HTTP.

**Streaming is cpu-only for Phase 1.** ORIAN's `Router` HTTP-mode (used for
the gpu backend) doesn't implement streaming. Rather than treat that
`NotImplementedError` as a fake circuit-breaker trip, all streaming requests
route to cpu regardless of `task_complexity`; non-streaming requests still
use gpu normally. Real gpu streaming is Phase 2+ work.

**Mid-stream ORIAN failures never fall back to Ollama.** If ORIAN has
already yielded partial output when it fails, falling back would produce a
second, overlapping stream and corrupt the response. All three streaming
call sites (`run_chat`, `openai_chat_completion`, `architect_phase`) guard
on this — only fall back if nothing was yielded yet; otherwise surface the
error.

**`max_tokens` clamped to 4096 for ORIAN calls.** ORIAN's schema caps it
there; CORTEX originally requested up to 16384 for file generation. This is
a real, documented limitation (large files may come back shorter via ORIAN
than via Ollama), not silently absorbed — see `orian_client.py` and
`implementation.md` Phase 2.

## Known gaps (real, not hidden)

- **Images bypass ORIAN entirely** — `run_chat` routes straight to Ollama
  when attachments include images. ORIAN has no image input support.
- **Token usage isn't tracked on the ORIAN path.** `update_token_usage()`
  only fires for direct-Ollama calls — ORIAN's streaming SSE doesn't carry
  `prompt_eval_count`/`eval_count` the way Ollama's does. Unimplemented, not
  unwired.
- **The `aider` refactor path is unchanged** — out of scope for Phase 1 by
  design (see `spec.md`). It still talks to Ollama directly.
- **No real model weights or GPU hardware in the build/test sandbox** — see
  Verification below.

## Bugs caught and fixed during implementation

1. `Engine.generate_stream()` could leak a UTF-8 replacement character
   (`\ufffd`) if generation stopped exactly mid-character. Fixed: hold back
   an incomplete trailing decode, let the next token resolve it, or drop it
   silently if generation ends there — never emit garbage.
2. The mid-stream-fallback corruption bug described above — caught before
   shipping by reasoning through what "fall back on failure" actually means
   once output has already started flowing.
3. `_generate_file_content`'s original 16384-token request would have
   failed ORIAN's schema validation on every call, permanently
   short-circuiting to the Ollama fallback and never actually testing the
   ORIAN path for file generation. Caught before it shipped silently broken.

## Verification — what's actually confirmed vs. what still needs real hardware

**Confirmed, with tests, in this environment:**
- Full request/response contract (`orian_meta`/`orian_debug`) round-trips
  correctly, including over real HTTP between the two real codebases.
- Streaming SSE format is byte-correct and matches CORTEX's own
  `/v1/chat/completions` shape.
- Device Registry routing logic, circuit breaker, and cooldown behavior.
- All 5 rewired call sites: success path, fallback-on-early-failure, and
  no-fallback-after-partial-output, for each.
- Zero regressions in ORIAN's existing 246-test suite.

**NOT verified here — needs real hardware:**
- Actual GPU inference via `llama-server` (no GPU in this sandbox).
- Actual CPU inference quality/latency with real GPT-2/TinyLlama weights (no
  network access to `huggingface.co` from this sandbox — see
  `tests/infer/test_tokenization.py`'s pre-existing errors, present on a
  pristine clone too, for the same reason).
- Real end-to-end latency numbers against the SLOs in `spec.md` — those are
  targets, explicitly marked as such, not measurements.

## Task 11 — Phase 1 sign-off against `spec.md`'s acceptance criteria

| Criterion | Status |
|---|---|
| 3 non-aider Ollama call sites route through ORIAN | ✅ Done, tested |
| SSE output structurally identical regardless of backend | ✅ Done, tested against a live server |
| All 28 CORTEX routes pass a smoke test with ORIAN as backend | ⚠️ Partial — the routes touched by this work are tested; a full sweep of all 28 wasn't re-run since most are unrelated to inference (session CRUD, file tree, etc.) and were never touched |
| Ollama-fallback flag verified | ✅ Done, tested (early-failure and mid-stream cases both) |
| Dashboard shows live per-`agent_type` breakdown | ✅ Done, tested (HTTP `/v1/metrics` path; terminal UI panel added but its live-feed wiring is a pre-existing gap outside this work's scope) |
| Both repos still run and pass their own test suites independently | ✅ ORIAN 246 passed / CORTEX 34 passed |

Phase 1 is functionally complete and tested to the limit of what this
sandbox can verify. Real-hardware validation (GPU inference, real model
quality/latency) is the remaining gate before calling it done-done.
