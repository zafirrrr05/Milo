# CLAUDE.md

Context for whoever (human or AI) works on this repo next.

## What this is

Two components, independently usable, integrated at an HTTP boundary:
- `orian/` — CPU/GPU LLM serving system (rate limiting, two-level caching,
  drift monitoring, OpenAI-compatible proxy).
- `cortex/` — multi-agent coding assistant (architect→coder build pipeline,
  role-routed chat, aider-based refactor).

`cortex/server/orian_client.py` is the seam: it wraps CORTEX's model calls
into ORIAN's schema and falls back to Ollama if ORIAN is unavailable.

## Where to look

- **Full system reference** (component inventory, connectivity map, SLOs,
  all 5 phases): `docs/orian_cortex_feature.txt`
- **Design spec**: `docs/spec.md`
- **Task-by-task implementation plan**: `docs/implementation.md`
- **What was actually decided and why**: `BUILD.md`
- **How to run it**: `setup.md`

## Conventions

- **The contract file is duplicated, not shared.** `orian/orian_serve/contract.py`
  and `cortex/server/orian_contract.py` must stay identical by hand. This is
  deliberate — neither subproject should import across the boundary.
- **Every ORIAN-integration code path has a fallback to the pre-integration
  Ollama behavior**, gated by `USE_ORIAN`. Never remove a fallback without
  also removing the flag.
- **Never fall back mid-stream.** If a streaming call to ORIAN has already
  yielded output when it fails, don't retry via Ollama — it produces a
  duplicated, corrupted response. Surface the error instead. See any of
  `run_chat`, `openai_chat_completion`, `architect_phase` for the pattern.
- **task_complexity is decided by the caller (CORTEX), not by ORIAN.**
  ORIAN's Device Registry only maps `task_complexity -> device`. The
  `agent_type -> task_complexity` heuristic lives in
  `cortex/server/orian_client.py`.

## Testing

Both subprojects have their own `tests/`. Real weights and GPU hardware
aren't available in most dev/CI sandboxes — tests use fake backends for
inference itself but exercise real code paths (real Pydantic validation,
real HTTP/SSE framing, real FastAPI routing) wherever possible.
`cortex/server/tests/test_e2e_integration.py` starts an actual local ORIAN
server and talks to it over real HTTP — the strongest verification
available without real model weights.

Run both suites before any PR:
```bash
cd orian && python -m pytest tests/ -q
cd cortex/server && python -m pytest tests/ -q
```

## Known gaps

See `BUILD.md`'s "Known gaps" section — images bypass ORIAN, token usage
isn't tracked on the ORIAN path, GPU streaming isn't implemented, `aider`
is untouched. These are documented limitations, not bugs to silently work
around — check `BUILD.md` before "fixing" one without reading why it's there.

## Current status

Phase 1 ("Foundation") is functionally complete and tested to the limit of
what a sandbox without real GPU/model access can verify. See `BUILD.md`'s
Task 11 sign-off table for the exact status of each acceptance criterion.
Phases 2-5 are planned in `docs/implementation.md` but not started.
