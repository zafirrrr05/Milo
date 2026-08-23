# Milo

**M**odel **I**nference and **L**ocal **O**rchestration

A self-hosted system for running an AI coding assistant entirely on your
own hardware — a multi-agent development workflow backed by an inference
layer purpose-built to serve it efficiently across CPU and GPU.

---

## Why Milo

Most local-LLM coding tools bolt a chat UI onto whatever's running in
Ollama and call it done. Milo treats serving as a first-class problem: the
same request pipeline that handles your architect agent's planning call
also decides whether that call is worth a cache lookup, which device it
should run on, and whether it's degrading gracefully if the GPU node is
unreachable — all visible on a live dashboard, not a black box.

## What it does

**Multi-agent build pipeline** — describe what you want built; an
architect agent plans the file structure, a coder agent implements each
file, with self-healing retries against real test runs.

**Role-routed chat** — six specialized modes (coding, architecture,
debugging, quick answers, explanations, review), each backed by the model
best suited to it.

**Refactoring via `aider`** for surgical edits to existing codebases.

**An inference layer built for this workload, not a generic proxy:**
- Two-level caching — exact-match (L1) and semantic similarity via HNSW
  (L2) — so repeated or near-duplicate requests never hit the model twice
- Priority-based rate limiting with adaptive capacity under system load
- CPU/GPU-aware routing: latency-sensitive requests go to the fast path,
  everything else runs where it's most efficient, with automatic failover
  and cooldown if a backend goes down
- A from-scratch CPU transformer engine (quantization, speculative
  decoding, flash attention, KV caching) — no GPU required to run at all
- Drift monitoring and a live dashboard breaking down performance by which
  agent is generating the traffic

## Architecture

```
                 ┌─────────────────────┐
                 │   Dashboard (web)    │
                 └──────────┬───────────┘
                             │
                 ┌───────────▼───────────┐
                 │   Agent orchestration  │   architect · coder · debug
                 │        (cortex)        │   quick · explain · review
                 └───────────┬───────────┘
                             │  OpenAI-compatible API
                 ┌───────────▼───────────┐
                 │   Rate limiter → Cache │
                 │   → Device Registry    │   (orian)
                 └──────┬──────────┬──────┘
                        │          │
                  ┌─────▼───┐  ┌───▼──────┐
                  │   CPU   │  │   GPU    │
                  │ engine  │  │ (optional)│
                  └─────────┘  └──────────┘
```

Two components, one clean boundary. Each runs standalone — point `cortex`
at Ollama and skip `orian` entirely, or run `orian` as a bare
OpenAI-compatible endpoint for anything else that speaks that protocol.
Run them together and `cortex`'s traffic flows through `orian`'s full
serving stack, tagged with enough context (which agent, how complex the
task) to route intelligently.

## Quick start

```bash
# 1. Inference layer
cd orian && pip install -e . && python -m orian_serve.proxy.server

# 2. Agent backend, pointed at it
cd cortex/server && pip install -r requirements.txt
USE_ORIAN=true ORIAN_BASE=http://localhost:8080 uvicorn main:app --reload

# 3. Dashboard
cd cortex/dashboard && npm install && npm run dev
```

Full setup, including CPU-only and GPU configurations, in
[`setup.md`](setup.md).

## Project structure

```
orian/          inference & serving layer — engine, cache, rate limiter, proxy
cortex/         agent layer — orchestration, build pipeline, dashboard
integration/    docker-compose to run both together
docs/           full system specification and roadmap
```

## Documentation

| | |
|---|---|
| [`setup.md`](setup.md) | Run it — three modes, GPU config, test commands |
| [`CLAUDE.md`](CLAUDE.md) | Codebase conventions, where things live |
| [`BUILD.md`](BUILD.md) | Design decisions and what's been verified |
| [`docs/`](docs/) | Full component reference, connectivity map, roadmap |

## Status

Core serving + agent integration is built and tested. Learned routing,
research benchmarking, and expanded GPU support are on the roadmap — see
[`docs/implementation.md`](docs/implementation.md).

## License

MIT.
