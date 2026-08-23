# Milo

**M**odel **I**nference and **L**ocal **O**rchestration.

Milo is a self-hosted system for running an AI coding assistant entirely on
your own hardware. It pairs a multi-agent development workflow — planning,
code generation, debugging, review — with an inference layer purpose-built
to serve it efficiently across CPU and GPU.

## What it does

- **Multi-agent build pipeline.** Describe what you want built; an architect
  agent plans the file structure, a coder agent implements each file, with
  self-healing retries against real test runs.
- **Role-routed chat.** Six specialized modes (coding, architecture,
  debugging, quick answers, explanations, review), each backed by the model
  best suited to it.
- **Refactoring via `aider`**, for surgical edits to existing codebases.
- **An inference layer that's actually built for this workload**: two-level
  caching (exact + semantic) so repeated or similar requests don't hit the
  model twice, priority-based rate limiting, drift monitoring, and
  CPU/GPU-aware routing that sends latency-sensitive requests to the fast
  path and everything else where it's most efficient.
- **A live dashboard** showing cache performance, system load, and
  per-agent request breakdowns.

## Architecture

Milo is two components with a clean boundary between them:

- **`orian/`** — the serving layer. An OpenAI-compatible API in front of a
  CPU inference engine and an optional GPU backend, with the caching, rate
  limiting, and monitoring above built in.
- **`cortex/`** — the agent layer. The dashboard, the build/chat/refactor
  logic, and the orchestration between roles.

Each runs standalone. Together, `cortex`'s agent traffic flows through
`orian`'s serving layer, tagged with enough context (which agent, how
complex the task) for it to route intelligently.

## Getting started

See [`setup.md`](setup.md) for the three ways to run it: `orian` alone,
`cortex` alone against Ollama, or both together.

## Documentation

- [`setup.md`](setup.md) — run it
- [`CLAUDE.md`](CLAUDE.md) — codebase conventions and where things live
- [`BUILD.md`](BUILD.md) — design decisions and what's been verified
- [`docs/`](docs/) — full system specification and roadmap

## License

MIT (both components).
