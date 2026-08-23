# Setup

Three ways to run this, depending on what you want.

## 1. ORIAN alone (CPU inference server)

```bash
cd orian
pip install -e .
python -m orian_serve.proxy.server
# or: docker compose -f examples/docker/docker-compose.yml up
```
Health check: `curl http://localhost:8080/health`

## 2. CORTEX alone (against Ollama, unchanged from before this work)

```bash
ollama serve                                   # separately
cd cortex/server && pip install -r requirements.txt
ORIAN_BASE=unused USE_ORIAN=false uvicorn main:app --reload
cd ../dashboard && npm install && npm run dev
```

## 3. Both together — CORTEX served by ORIAN

```bash
# Terminal 1 — ORIAN
cd orian && pip install -e . && python -m orian_serve.proxy.server

# Terminal 2 — CORTEX backend, pointed at ORIAN
cd cortex/server && pip install -r requirements.txt
USE_ORIAN=true ORIAN_BASE=http://localhost:8080 uvicorn main:app --reload

# Terminal 3 — dashboard
cd cortex/dashboard && npm install && npm run dev
```

Open the dashboard, start a chat or a build — traffic now flows through
ORIAN. If ORIAN goes down mid-session, CORTEX falls back to Ollama
automatically (`USE_ORIAN=false` forces this path always).

## GPU path

Requires a running `llama-server` instance (llama.cpp GPU offload) reachable
by ORIAN's Device Registry. Point it at your GGUF model:
```bash
llama-server -m /path/to/model.gguf --port 8081
```
ORIAN's `LLMGate(gpu_backend="http://localhost:8081")` picks it up — wire
this into however you construct the gate for your deployment. Requests
tagged `task_complexity: "high"` route there; everything else stays on cpu.
Streaming always uses cpu in this version — see `BUILD.md`.

## Running the tests

```bash
cd orian && python -m pytest tests/ -q
cd cortex/server && python -m pytest tests/ -q
```

`tests/infer/test_tokenization.py` (ORIAN) needs network access to
`huggingface.co` to download the GPT-2 vocab — it'll error without it,
independent of anything in this repo. `tests/test_e2e_integration.py`
(CORTEX) starts a real local ORIAN server on port 18080 and talks to it for
real; no network access needed for that one.

## Configuration reference

| Variable | Where | Default | Meaning |
|---|---|---|---|
| `ORIAN_BASE` | CORTEX | `http://localhost:8080` | Where the shim sends requests |
| `USE_ORIAN` | CORTEX | `true` | Feature flag — `false` bypasses ORIAN entirely |
| `OLLAMA_BASE` | CORTEX | `http://localhost:11434` | Fallback target |
