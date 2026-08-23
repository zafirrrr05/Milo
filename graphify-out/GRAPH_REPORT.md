# Graph Report - Milo  (2026-08-23)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 1845 nodes · 3091 edges · 115 communities (97 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 97 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16
- Community 17
- Community 18
- Community 19
- Community 20
- Community 21
- Community 22
- Community 23
- Community 24
- Community 25
- Community 26
- Community 27
- Community 28
- Community 29
- Community 30
- Community 31
- Community 32
- Community 33
- Community 34
- Community 35
- Community 36
- Community 37
- Community 38
- Community 39
- Community 40
- Community 41
- Community 42
- Community 43
- Community 44
- Community 45
- Community 46
- Community 47
- Community 48
- Community 49
- Community 50
- Community 51
- Community 52
- Community 53
- Community 54
- Community 55
- Community 56
- Community 57
- Community 58
- Community 59
- Community 60
- Community 61
- Community 62
- Community 63
- Community 64
- Community 65
- Community 66
- Community 67
- Community 68
- Community 69
- Community 70
- Community 71
- Community 72
- Community 73
- Community 74
- Community 75
- Community 76
- Community 77
- Community 78
- Community 79
- Community 80
- Community 81
- Community 82
- Community 83
- Community 84
- Community 85
- Community 86
- Community 87
- Community 88
- Community 89
- Community 90
- Community 91
- Community 92
- Community 93
- Community 94
- Community 95
- Community 96
- Community 97
- Community 98
- Community 99
- Community 102
- Community 103
- Community 104
- Community 105
- Community 106
- Community 107
- Community 108
- Community 109
- Community 114

## God Nodes (most connected - your core abstractions)
1. `KVCache` - 44 edges
2. `Engine` - 35 edges
3. `ExactCache` - 35 edges
4. `LLMGate` - 34 edges
5. `SemanticCache` - 34 edges
6. `InferenceRequest` - 28 edges
7. `quantize_weight()` - 28 edges
8. `PriorityLanes` - 28 edges
9. `DriftMonitor` - 26 edges
10. `TokenBucket` - 24 edges

## Surprising Connections (you probably didn't know these)
- `__getattr__()` --uses--> `LLMGate`  [INFERRED]
  Milo/orian/orian_serve/__init__.py → Milo/orian/orian_serve/LLMgate.py
- `live_orian_server()` --uses--> `LLMGate`  [INFERRED]
  Milo/cortex/server/tests/test_e2e_integration.py → Milo/orian/orian_serve/LLMgate.py
- `BatchBudget` --uses--> `InferenceRequest`  [INFERRED]
  Milo/orian/orian_infer/batching/budget.py → Milo/orian/orian_infer/batching/queue.py
- `BatchScheduler` --uses--> `BatchBudget`  [INFERRED]
  Milo/orian/orian_infer/batching/scheduler.py → Milo/orian/orian_infer/batching/budget.py
- `BatchScheduler` --uses--> `InferenceRequest`  [INFERRED]
  Milo/orian/orian_infer/batching/scheduler.py → Milo/orian/orian_infer/batching/queue.py

## Import Cycles
- None detected.

## Communities (115 total, 18 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (70): AgentOutput(), AgentOutputProps, CommandPalette(), CommandPaletteProps, AppBar(), AppBarProps, CommandBar(), CommandBarProps (+62 more)

### Community 1 - "Community 1"
Cohesion: 0.05
Nodes (45): load_bin(), _load_bin_via_pickle(), _load_bin_via_torch(), _normalize_key(), dtype, ndarray, bin_loader.py — Loads HuggingFace pytorch_model.bin weights. HuggingFace .bin…, Placeholder for torch storage types during pickle parsing. (+37 more)

### Community 2 - "Community 2"
Cohesion: 0.06
Nodes (39): main(), measure_attention(), attention_memory.py — Flash attention memory vs naive attention across sequence…, flash_attention(), naive_attention(), ndarray, flash_attention.py — Flash Attention and naive attention in pure NumPy.…, Standard scaled dot-product attention. Materializes the full (seq_len ×… (+31 more)

### Community 3 - "Community 3"
Cohesion: 0.07
Nodes (39): BaseHTTPMiddleware, FastAPI, OrianDebug, OrianMeta, BaseModel, orian_cortex_contract.py — Shared request/response metadata contract between…, Attached to an outgoing request (CORTEX -> ORIAN). Every field is optional so a…, Attached to the response (ORIAN -> CORTEX). Lets CORTEX's dashboard, and later… (+31 more)

### Community 4 - "Community 4"
Cohesion: 0.06
Nodes (24): default_heuristic(), DeviceRegistry, device_registry.py — Picks a backend (cpu | gpu) per request and falls back…, task_complexity -> device. 'high' prefers gpu; everything else cpu., Usage: registry = DeviceRegistry(cpu_backend=Router(engine)) registry =…, Which device WOULD handle this request right now., Returns (text, device_used, degraded)., Streaming counterpart. HONEST LIMITATION: Router's HTTP mode (used for the gpu… (+16 more)

### Community 5 - "Community 5"
Cohesion: 0.05
Nodes (26): _bytes_to_unicode(), bpe.py — Byte-Pair Encoding tokenizer. Implements encode (text → token IDs) and…, Returns a mapping from byte values (0-255) to unicode characters. GPT-2's byte-…, Args: model_name: One of 'gpt2', 'gpt2-medium', 'tinyllama', Tokenizer package — BPE tokenizer with no transformers runtime dependency., _cache_path(), _download_tokenizer_json(), load_merges() (+18 more)

### Community 6 - "Community 6"
Cohesion: 0.08
Nodes (42): create_session(), Create a new session and return its metadata., Live-update the MODEL_ROUTER. No restart needed., update_router(), agent_aider(), agent_build(), agent_chat(), AgentSettingsRequest (+34 more)

### Community 7 - "Community 7"
Cohesion: 0.05
Nodes (40): cmdk, dependencies, cmdk, fuse.js, next, @radix-ui/react-dialog, react, react-dom (+32 more)

### Community 8 - "Community 8"
Cohesion: 0.10
Nodes (35): architect_phase(), coder_phase(), extract_code_content(), _generate_file_content(), Any, Cortex — File Writer Agent Two-phase build pipeline: Phase 1 (Architect):…, Phase 2: Coder generates each file using non-streaming completion. Key: non-…, Priority extraction chain: 1. Content inside a code fence (```...```) 2. First… (+27 more)

### Community 9 - "Community 9"
Cohesion: 0.11
Nodes (18): openai_chat_completion(), OpenAI-compatible /v1/chat/completions endpoint., _clamp_max_tokens(), orian_chat_once(), orian_chat_stream(), _orian_meta(), orian_client.py — ORIAN client shim (implementation.md Task 6). Wraps both of…, Non-streaming counterpart. Raises on failure (Task 9 handles fallback). (+10 more)

### Community 10 - "Community 10"
Cohesion: 0.07
Nodes (31): list_sessions(), List all sessions (no event history, just summaries)., check_ollama_health(), Quick health probe for Ollama., file_tree(), get_agent_settings(), get_benchmarks(), get_notifications() (+23 more)

### Community 11 - "Community 11"
Cohesion: 0.07
Nodes (25): Architecture decisions, Bugs caught and fixed during implementation, BUILD.md — Decisions Made, Known gaps (real, not hidden), Task 11 — Phase 1 sign-off against `spec.md`'s acceptance criteria, Verification — what's actually confirmed vs. what still needs real hardware, Conventions, Current status (+17 more)

### Community 12 - "Community 12"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 13 - "Community 13"
Cohesion: 0.13
Nodes (21): main(), infer_vs_huggingface.py — Benchmark Orian Infer vs HuggingFace baseline. Runs…, main(), speculative_speedup.py — Benchmark speculative decoding speedup vs greedy. Runs…, compare_with_huggingface(), _print_comparison(), compare.py — Compare Orian Infer against HuggingFace baseline. Runs the same…, Print a side-by-side comparison table. (+13 more)

### Community 14 - "Community 14"
Cohesion: 0.10
Nodes (9): CacheAnalytics, CacheLayerStats, analytics.py — Cache analytics: per-layer hit rate, miss rate, latency saved.…, Statistics for a single cache layer., Tracks and reports cache performance metrics across L1 and L2. Thread-safe.…, Args: avg_inference_ms: Estimated inference latency in ms — used to compute…, Return a structured dict of cache metrics. Returns: Dict with l1, l2, and…, test_cache_analytics.py — Tests for CacheAnalytics. (+1 more)

### Community 15 - "Community 15"
Cohesion: 0.09
Nodes (18): BagOfWordsEmbedder, Embedder, _hash_token(), ndarray, embedder.py — CPU sentence embedder for the semantic cache. Converts prompt…, Args: dim: Embedding dimension (used for BoW fallback), Embed a text string into a unit-normalised vector. Args: text: Input string…, Embed a list of strings. Args: texts: List of strings Returns: np.ndarray of… (+10 more)

### Community 16 - "Community 16"
Cohesion: 0.12
Nodes (14): Dashboard package — real-time terminal UI for Orian Serve metrics., MetricSnapshot, MetricsStore, metrics_store.py — In-memory ring buffer for real-time dashboard metrics.…, A single second's worth of metrics., Ring buffer of MetricSnapshot objects. Thread-safe. New snapshots are pushed…, Return the average of all snapshots within the last window_seconds., _bar() (+6 more)

### Community 17 - "Community 17"
Cohesion: 0.12
Nodes (14): main(), quantization_accuracy.py — Quantization error vs compression tradeoff. Usage:…, compute_layer_error(), LayerError, ndarray, error_analysis.py — Quantization error analysis and accuracy vs compression…, Compute quantization error for every weight in the dict. Skips biases,…, Quantization error statistics for a single layer. (+6 more)

### Community 18 - "Community 18"
Cohesion: 0.14
Nodes (18): linear(), dequant.py — Dequantization and quantized matrix multiplication. At inference…, Unified linear projection that handles both FP32 and quantized weights. This is…, memory_reduction_factor(), ndarray, quantize_model_weights(), _quantize_per_channel(), _quantize_per_tensor() (+10 more)

### Community 19 - "Community 19"
Cohesion: 0.13
Nodes (14): Axes, _plot_flash_attention(), _plot_naive_attention(), Figure, tiling_visualizer.py — Visualizes Flash Attention tiling vs naive attention.…, Draw the flash attention tiling pattern with computation order., Plot peak memory usage vs sequence length for naive vs flash attention. Args:…, Generate a side-by-side visualization of naive vs flash attention memory access… (+6 more)

### Community 20 - "Community 20"
Cohesion: 0.10
Nodes (11): HNSWLayer, List of all node IDs in this layer., A single layer in the HNSW graph. Stores the adjacency list (neighbors) for…, Args: M: Maximum number of bidirectional connections per node. M=16 is the…, Register a node with an empty neighbor list., Set the neighbor list for a node, capped at M. Args: node_id: Node to update…, Return neighbors of a node. Args: node_id: Node to query Returns: List of…, Return True if the node exists in this layer. (+3 more)

### Community 21 - "Community 21"
Cohesion: 0.12
Nodes (8): Token bucket rate limiter. Tokens refill at `refill_rate` per second up to…, Args: capacity: Maximum tokens the bucket can hold refill_rate: Tokens added…, Attempt to consume `cost` tokens. Args: cost: Number of tokens to consume…, Add tokens based on elapsed time since last refill., Reduce refill rate by `factor` (e.g. 0.8 = reduce by 20%). Called by…, Restore refill rate to the original value. Called by SystemMonitor when system…, TokenBucket, TestTokenBucket

### Community 22 - "Community 22"
Cohesion: 0.10
Nodes (14): FakeGenEngine, live_orian_server(), point_shim_at_live_server(), asyncio, fixture, test_e2e_integration.py — Task 10. Starts ORIAN's real FastAPI server…, Case A from orian_cortex_feature.txt, exercised for real., Confirms the orian_meta -> orian_debug contract actually works over the wire,… (+6 more)

### Community 23 - "Community 23"
Cohesion: 0.16
Nodes (16): _gelu(), _get_rows(), _merge_heads(), ndarray, engine.py — Public Engine API for Orian Infer. Assembles the full transformer…, Run a full forward pass and return logits + updated KV cache. Args: token_ids:…, Return logits for a token sequence without caching. Used by speculative…, Embedding lookup: embedding[indices]. (+8 more)

### Community 24 - "Community 24"
Cohesion: 0.11
Nodes (11): LLMgate.py — Public LLMGate class: the unified entry point for Orian Serve.…, system_monitor.py — Real-time CPU/RAM monitor that drives adaptive rate…, Return current system metrics., Background system monitor that adaptively adjusts rate limits. Thresholds: -…, Args: lanes: PriorityLanes instance to control poll_interval: Seconds between…, Start the background monitoring thread., Stop the monitoring thread., Main monitoring loop. (+3 more)

### Community 25 - "Community 25"
Cohesion: 0.13
Nodes (6): ExactCache, Current number of entries., SHA256-keyed exact match cache. Thread-safe. Supports TTL expiry and size…, Args: max_size: Maximum entries before LRU eviction ttl_seconds: Entry lifetime…, test_exact_cache.py — Tests for the L1 exact match cache., TestExactCache

### Community 26 - "Community 26"
Cohesion: 0.13
Nodes (7): Insert a (prompt, response) pair into the semantic cache. Args: prompt: Input…, HNSW-backed semantic similarity cache. For each new prompt: 1. Embed the prompt…, Look up a semantically similar prompt. Args: prompt: Input prompt string…, SemanticCache, test_semantic_cache.py — Tests for the L2 semantic similarity cache., At a very low threshold, even different prompts should match., TestSemanticCache

### Community 27 - "Community 27"
Cohesion: 0.11
Nodes (9): Args: backend: Engine instance or upstream API URL (cpu path) gpu_backend:…, PriorityLanes, Two-lane rate limiter: high-priority and standard. High-priority lane: 2×…, Consume tokens from the appropriate lane. Args: cost: Token cost of the request…, Estimate cost from prompt and consume from appropriate lane. Args: prompt:…, Reduce refill rates on both lanes (called by SystemMonitor)., Restore refill rates to original values., High bucket (capacity=200) can absorb more than standard (capacity=100). (+1 more)

### Community 28 - "Community 28"
Cohesion: 0.10
Nodes (20): clear_all_sessions(), delete_session(), get_session(), init_db(), Cortex — Session State Manager SQLite-backed persistent session storage with…, Get a full session with its complete event history for replay., Delete a specific session and its events., Clear all sessions. Returns count deleted. (+12 more)

### Community 29 - "Community 29"
Cohesion: 0.14
Nodes (12): Drafter, _log_softmax(), ndarray, drafter.py — Draft model for speculative decoding. The drafter is a small, fast…, Numerically stable log-softmax., Wraps a small Engine as the draft model. Generates K candidate tokens…, Args: draft_model_name: Name of the small model to use as drafter. Must be…, Lazy-load the draft engine on first use. (+4 more)

### Community 30 - "Community 30"
Cohesion: 0.16
Nodes (14): graph.py — HNSW graph: insertion and k-NN search. Implements the full HNSW…, layer.py — Layer data structure for the HNSW graph. Each layer in HNSW is a…, _cosine_distance(), _euclidean_distance(), greedy_search_layer(), ndarray, search.py — Greedy approximate nearest-neighbour search in the HNSW graph.…, Select M diverse neighbors using the HNSW heuristic. The simple approach (take… (+6 more)

### Community 31 - "Community 31"
Cohesion: 0.13
Nodes (9): BatchBudget, ndarray, Enforces a maximum token budget per batch. Usage: budget =…, Args: max_tokens: Maximum total tokens (prompt + generation) per batch, Split requests into accepted (within budget) and rejected (over budget).…, Estimate total token cost for a list of requests. Args: requests: List of…, Pad variable-length token sequences to the same length. Args: sequences: List…, Simple test tokenizer: one token per word. (+1 more)

### Community 32 - "Community 32"
Cohesion: 0.14
Nodes (7): Args: maxsize: Maximum queue size (0 = unlimited), Submit an inference request to the queue. Args: prompt: Input text max_tokens:…, Track completed requests for monitoring., Return approximate queue depth., Thread-safe priority queue for inference requests. High-priority requests…, RequestQueue, TestRequestQueue

### Community 33 - "Community 33"
Cohesion: 0.14
Nodes (12): accept_reject_step(), ndarray, Run one accept/reject step and return accepted tokens + a correction token.…, engine, _make_log_probs(), MockVerifier, ndarray, When first token is rejected, we get 0 accepted + 1 correction. (+4 more)

### Community 34 - "Community 34"
Cohesion: 0.12
Nodes (9): HNSWGraph, ndarray, Find the k approximate nearest neighbours of a query vector. Args: query: Query…, Like search(), but returns (similarity_score, node_id) pairs. Similarity = 1 -…, Draw the insertion layer from the exponential distribution. P(layer = l) ∝…, Hierarchical Navigable Small World graph for approximate nearest-neighbour…, Insert a vector into the graph. Args: vector: 1-D float32 array of length…, HNSW vector index — implemented from scratch, no FAISS, no Chroma. (+1 more)

### Community 35 - "Community 35"
Cohesion: 0.23
Nodes (5): KVCache, Per-layer Key-Value cache for incremental transformer decoding. Stores K and V…, _make_kv(), After evicting 2 oldest, remaining values should be the newest ones., TestKVCache

### Community 36 - "Community 36"
Cohesion: 0.16
Nodes (8): ErrorAnalyzer, Figure, Print a table of per-layer quantization errors., Plot quantization error (MSE) and PSNR per layer. Args: save_path: If provided,…, Return results as a list of dicts (for JSON serialization)., Analyzes quantization error across a full model's weight dict. Usage: analyzer…, A single layer quantized per_channel should have lower or equal MSE than…, TestErrorAnalyzer

### Community 37 - "Community 37"
Cohesion: 0.18
Nodes (9): CostEstimator, cost_estimator.py — Estimates compute cost of an inference request. Cost =…, Estimates the token cost of an inference request. Uses a simple whitespace-…, Args: tokenizer_fn: Optional real tokenizer function(text) → list[int] If None,…, Adaptive rate limiter — cost-aware, system-load-driven request throttling., priority_lanes.py — Two-lane priority routing for rate limiting. High-priority…, token_bucket.py — Token bucket rate limiting algorithm. The token bucket is…, test_rate_limiter.py — Tests for token bucket, leaky bucket, and priority lanes. (+1 more)

### Community 38 - "Community 38"
Cohesion: 0.20
Nodes (10): Enum, DriftType, FeatureDrift, concept_drift.py — Drift type definitions and detection functions. Three drift…, Feature drift: specific input token distributions have shifted. Detected via…, Drift monitoring package., monitor.py — Background drift monitoring daemon. Runs as a background thread,…, test_concept_drift.py — Tests for all three drift type detectors. (+2 more)

### Community 39 - "Community 39"
Cohesion: 0.14
Nodes (9): Exception, InferenceRequest, Dequeue up to max_batch_size requests. Blocks for up to `timeout` seconds…, A single inference request submitted to the batch scheduler. Attributes:…, Called by scheduler when generation is complete., Called by scheduler on failure., Block until result is ready. Args: timeout: Maximum seconds to wait (None =…, Higher priority sorts first; ties broken by submit_time. (+1 more)

### Community 40 - "Community 40"
Cohesion: 0.18
Nodes (7): main(), infer_only.py — Orian Infer standalone example. Demonstrates loading the…, Engine, Generator version of generate(): yields text increments as tokens are produced,…, CPU-only inference engine for GPT-2 and TinyLlama. Quickstart: engine =…, Generate text continuation for a prompt. Args: prompt: Input text max_tokens:…, Orian Infer — CPU-only inference engine for transformer models. Supports GPT-2…

### Community 41 - "Community 41"
Cohesion: 0.12
Nodes (9): BatchScheduler, Main scheduling loop — runs in background thread., Run the engine on a batch of requests and deliver results., Current number of requests waiting in queue., Background batch inference scheduler. Pulls requests from a queue, batches…, Args: engine: Orian Infer Engine instance max_batch_size: Maximum requests per…, Start the background scheduling thread., Stop the background thread gracefully. (+1 more)

### Community 42 - "Community 42"
Cohesion: 0.16
Nodes (12): Speculative decoding package — draft + verify for faster CPU inference., token_tree.py — Token tree management for speculative decoding. Manages the…, Top-level speculative decoding generation loop. Runs speculative decoding until…, run_speculative_loop(), _log_softmax(), ndarray, verifier.py — Verifier for speculative decoding. The verifier is the larger,…, Sample a corrected token from the verifier at a rejection position. When the… (+4 more)

### Community 43 - "Community 43"
Cohesion: 0.14
Nodes (7): DriftMonitor, Return 'ok', 'warning', or 'critical' based on latest results., Background thread that watches for statistical drift in LLM inputs/outputs.…, Record an incoming request for drift tracking. Args: token_ids: Token IDs of…, Inject a large distribution shift and verify detection., AlertEmitter's alert_count increases when drift is detected., TestDriftMonitor

### Community 44 - "Community 44"
Cohesion: 0.18
Nodes (9): kl_divergence(), psi(), ndarray, statistics.py — Statistical tests for drift detection. Implements KL…, KL divergence D(P||Q) = sum(P * log(P/Q)). Both arrays must sum to 1…, Population Stability Index. PSI = sum((current% - baseline%) * ln(current% /…, test_drift.py — Tests for drift statistics and monitor. Key assertion:…, TestKLDivergence (+1 more)

### Community 45 - "Community 45"
Cohesion: 0.14
Nodes (9): LLMGate, Same as complete_with_debug(), returning just the text — unchanged…, Generate a completion, routing through cache, rate limiter, and the cpu/gpu…, Per-agent_type {count, avg_latency_ms} — Task 5's dashboard data., Streaming counterpart to complete(). Same rate-limit + cache pipeline as…, Production LLM gateway with caching, rate limiting, and drift monitoring.…, Return current metrics dict (for dashboard and /v1/metrics endpoint)., Return a FastAPI middleware wrapping this gate. Requires fastapi. (+1 more)

### Community 46 - "Community 46"
Cohesion: 0.16
Nodes (9): FakeConfig, FakeTokenizer, make_fake_engine(), test_engine_streaming.py — Task 2: Engine.generate_stream(). Real code path,…, Documented Phase 1 limitation: streaming through the draft/verify loop isn't…, decode() is only correct on the FULL cumulative prefix — mirrors real…, Engine.__new__ skips __init__ (and its load_model() network call)., More direct test of the redecode-full-prefix contract itself. (+1 more)

### Community 47 - "Community 47"
Cohesion: 0.13
Nodes (10): ActivationRecorder, calibrate_model(), ndarray, calibration.py — Activation-based calibration for improved quantization scales.…, Run calibration prompts through the model to record activation ranges. The…, Records the min/max activation values seen at each named hook point. Used…, Record the activation range for a named layer. Uses exponential moving average…, Return recorded (min, max) range per layer name. Returns: Dict mapping layer… (+2 more)

### Community 48 - "Community 48"
Cohesion: 0.12
Nodes (8): LeakyBucket, leaky_bucket.py — Leaky bucket algorithm for traffic shaping. The leaky bucket…, Leaky bucket traffic shaper. Requests are queued and drained at a fixed…, Args: drain_rate: Requests processed per second max_queue: Maximum queue depth…, Start the drain thread., Stop the drain thread., Enqueue a callable to be executed at the drain rate. Args: fn: Zero-argument…, Drain the queue at drain_rate requests per second.

### Community 49 - "Community 49"
Cohesion: 0.12
Nodes (15): ⚡ Build Cycle Phase (Architect → Coder), 💬 Chat Loop (Role-Routed), 🥊 Competitive Analysis, 🛠️ Core Capabilities, 🚀 Cortex, ✨ Developed with ❤️ by Taitilchheda, 🚀 Getting Started, 📡 High-Level Overview (+7 more)

### Community 50 - "Community 50"
Cohesion: 0.15
Nodes (9): Args: model: Model name: 'gpt2', 'gpt2-medium', 'tinyllama' quantize: If True,…, BPETokenizer, Split text into pre-tokenization units using GPT-2's regex., Encode a string into a list of token IDs. Args: text: Input text string…, Decode a list of token IDs back into a string. Args: token_ids: List of integer…, Number of tokens in the vocabulary., Byte-Pair Encoding tokenizer compatible with GPT-2 and TinyLlama. Usage:…, Return all adjacent symbol pairs in a word tuple. (+1 more)

### Community 51 - "Community 51"
Cohesion: 0.18
Nodes (6): MemoryManager, Total tokens evicted since this manager was created., Manages KV cache memory usage with configurable budget enforcement. When the…, Args: budget_bytes: Maximum cache size in bytes (default: 2GB) evict_fraction:…, Set a tiny budget so any cache triggers eviction., TestMemoryManager

### Community 52 - "Community 52"
Cohesion: 0.12
Nodes (7): LRUCache, eviction.py — TTL and LRU eviction policies for cache management. Provides the…, Generic LRU cache with optional TTL expiry. Uses an OrderedDict to maintain…, Retrieve a value, updating its recency. Returns None if key is missing or…, Insert or update a key-value pair., Remove a key. Returns True if it existed., Scan and remove all expired entries. Returns count removed.

### Community 53 - "Community 53"
Cohesion: 0.12
Nodes (15): Benchmark Results, How it works, Installation, License, Optimized Resource-aware Inference & Adaptive Networking, ORIAN, Orian Infer — CPU Inference Engine, Orian Serve — Production Gateway (+7 more)

### Community 54 - "Community 54"
Cohesion: 0.19
Nodes (9): clear_conversation_memory(), _collect(), fixture, test_orchestrator_orian_integration.py — Tasks 7, 8, 9: the three non-aider…, Known Phase 1 gap: ORIAN has no image support. Must not silently drop images —…, add_event/update_token_usage are aiosqlite-backed — stub them so these tests…, The bug this guards against: falling back after partial ORIAN output was…, stub_db_writes() (+1 more)

### Community 55 - "Community 55"
Cohesion: 0.16
Nodes (9): main(), make_corpus(), full_stack.py — Orian Infer + Orian Serve together. Builds an Engine, wraps it…, main(), MockBackend, serve_only.py — Orian Serve standalone example. Wraps any OpenAI-compatible API…, Simulates an LLM API call with a fixed latency., __getattr__() (+1 more)

### Community 56 - "Community 56"
Cohesion: 0.23
Nodes (8): CovariateShift, Covariate shift: input distribution P(X) has changed. Detected via PSI…, generate_report(), Generate a markdown drift report from a list of DriftResult objects. Args:…, _make_hist(), ndarray, TestCovariateShift, TestReport

### Community 57 - "Community 57"
Cohesion: 0.21
Nodes (7): Tracks statistics for the speculative decoding process. Attributes:…, Fraction of draft tokens accepted by the verifier., Effective speedup vs greedy decoding. Each speculative step generates (accepted…, TokenTree, If all K=4 drafts accepted + 1 bonus, speedup = (4+1)/1 = 5., If 0 accepted + 1 correction per step, speedup = 1., TestTokenTree

### Community 58 - "Community 58"
Cohesion: 0.31
Nodes (4): CacheWarmer, Pre-insert prompt embeddings into the semantic cache without calling the LLM.…, Warms the exact and semantic caches from a seed prompt corpus. Usage: warmer =…, TestCacheWarmer

### Community 59 - "Community 59"
Cohesion: 0.20
Nodes (4): AlertEmitter, alert.py — Drift alert emitter. Emits alerts via: stderr log, optional webhook…, Emits drift alerts through configured channels. Usage: emitter =…, Emit a drift alert through all configured channels. Args: drift_type:…

### Community 60 - "Community 60"
Cohesion: 0.24
Nodes (4): _collect(), test_file_writer_orian_integration.py — Tasks 7, 8, 9 for the build pipeline…, TestArchitectPhaseOrianPath, TestGenerateFileContentOrianPath

### Community 61 - "Community 61"
Cohesion: 0.25
Nodes (4): _collect(), test_openai_and_commit_orian_integration.py — Tasks 7-9 for the remaining two…, TestGitAutoCommitOrianPath, TestOpenAIChatCompletionOrianPath

### Community 62 - "Community 62"
Cohesion: 0.18
Nodes (10): Implementation Plan — All Phases, Joint, PHASE 1 — Foundation, PHASE 2 — Optimization & Aider Integration, PHASE 3 — Agent Awareness, PHASE 4 — Adaptive Routing, PHASE 5 — Research Validation, Sync point (+2 more)

### Community 63 - "Community 63"
Cohesion: 0.18
Nodes (10): 1. Problem, 2. Overall goals, 3. Alternatives considered (Phase 1 integration approach), PHASE 1 — Foundation, PHASE 2 — Optimization & Aider Integration, PHASE 3 — Agent Awareness, PHASE 4 — Adaptive Routing, PHASE 5 — Research Validation (+2 more)

### Community 64 - "Community 64"
Cohesion: 0.31
Nodes (3): quantize_weight(), Quantize a FP32 weight matrix to INT8. For 2D weight matrices (out_features,…, TestQuantizeWeight

### Community 65 - "Community 65"
Cohesion: 0.27
Nodes (4): ndarray, The nearest neighbour of a vector in the graph should be itself., recall@10 vs brute force should be ≥ 0.7 on 200 points., TestHNSWGraph

### Community 66 - "Community 66"
Cohesion: 0.20
Nodes (9): Allowed Runtime Dependencies, Contributing to ORIAN, Development Guidelines, Getting Started, orian_infer, orian_serve, Project Structure, Running Tests (+1 more)

### Community 67 - "Community 67"
Cohesion: 0.29
Nodes (5): budget.py — Per-batch token budget enforcement. Prevents a single batch from…, Continuous batching package — dynamic request scheduling for CPU inference., queue.py — Thread-safe priority request queue for batch inference scheduling.…, scheduler.py — Continuous batch scheduler for CPU inference. Runs a background…, test_batching.py — Tests for RequestQueue, BatchBudget, and BatchScheduler.

### Community 68 - "Community 68"
Cohesion: 0.29
Nodes (5): exact_cache.py — L1 exact match cache using SHA256 hashing. The fastest…, Two-layer semantic cache: exact match (L1) + HNSW vector similarity (L2)., semantic_cache.py — L2 semantic similarity cache using HNSW. Catches near-…, warmer.py — Pre-populates the cache from a seed prompt corpus. Cache warming…, test_cache_warmer.py — Tests for the cache warmer.

### Community 69 - "Community 69"
Cohesion: 0.20
Nodes (5): Remove a specific prompt from the cache. Args: prompt: Prompt to invalidate…, Remove the least-recently-used entry., Compute SHA256 hash of the prompt string., Look up a prompt. Returns cached response or None on miss. Args: prompt: Raw…, Store a (prompt, response) pair. Evicts the least-recently-used entry if at…

### Community 72 - "Community 72"
Cohesion: 0.28
Nodes (4): DriftResult, ndarray, Result of a drift detection test., report.py — Auto-generates a markdown drift report from monitor results.

### Community 73 - "Community 73"
Cohesion: 0.25
Nodes (7): Flash Attention Memory, HNSW Recall@10, Methodology, ORIAN Benchmark Results, Orian Infer vs HuggingFace, Orian Serve Cache Savings, Speculative Decoding

### Community 74 - "Community 74"
Cohesion: 0.25
Nodes (7): Cache Warming, Installation, Library Mode (FastAPI middleware), LLMGate Options, Metrics, Orian Serve — Usage Guide, Proxy Mode (standalone server)

### Community 75 - "Community 75"
Cohesion: 0.32
Nodes (4): cache.py — Incremental Key-Value cache for transformer decoding. During…, KV Cache package — incremental token cache with memory budget management., memory_manager.py — Budget-aware KV cache memory manager. Monitors total KV…, test_kv_cache.py — Tests for KVCache and MemoryManager. Tests: - Cache grows…

### Community 76 - "Community 76"
Cohesion: 0.36
Nodes (4): dequantize(), Dequantize an INT8 weight back to approximate FP32. For per-channel: w_fp32[i,…, MSE between original and dequantized should be small., TestDequantize

### Community 77 - "Community 77"
Cohesion: 0.33
Nodes (6): OrianDebug, OrianMeta, BaseModel, orian_cortex_contract.py — Shared request/response metadata contract between…, Attached to an outgoing request (CORTEX -> ORIAN). Every field is optional so a…, Attached to the response (ORIAN -> CORTEX). Lets CORTEX's dashboard, and later…

### Community 78 - "Community 78"
Cohesion: 0.33
Nodes (6): OrianDebug, OrianMeta, BaseModel, orian_cortex_contract.py — Shared request/response metadata contract between…, Attached to an outgoing request (CORTEX -> ORIAN). Every field is optional so a…, Attached to the response (ORIAN -> CORTEX). Lets CORTEX's dashboard, and later…

### Community 79 - "Community 79"
Cohesion: 0.29
Nodes (6): Benchmark CLI, Engine Options, Installation, Orian Infer — Usage Guide, Quickstart, Supported Models

### Community 80 - "Community 80"
Cohesion: 0.38
Nodes (4): ndarray, quantized_matmul(), Perform a linear projection using a quantized weight matrix. Computes: output =…, TestQuantizedMatmul

### Community 81 - "Community 81"
Cohesion: 0.43
Nodes (4): ConceptDrift, Concept drift: model output confidence has shifted. Detected via KL divergence…, High → low confidence shift should be detected., TestConceptDrift

### Community 82 - "Community 82"
Cohesion: 0.43
Nodes (3): ks_test(), Kolmogorov-Smirnov two-sample test. Returns (ks_statistic, p_value).…, TestKSTest

### Community 83 - "Community 83"
Cohesion: 0.33
Nodes (6): fetch_ollama_models(), Fetch installed models from Ollama with real file sizes., Real-data advisor: fetches actual model sizes from Ollama, applies 1.15×…, recommend_models(), OpenAI-compatible model list from Ollama., v1_models()

### Community 84 - "Community 84"
Cohesion: 0.47
Nodes (5): brute_force_knn(), main(), ndarray, hnsw_recall.py — HNSW recall@k vs brute-force across dataset sizes. Usage:…, recall_at_k()

### Community 85 - "Community 85"
Cohesion: 0.33
Nodes (5): Data Flow (Full Stack), Design Decisions, Module Responsibilities, ORIAN — System Architecture, Overview

### Community 86 - "Community 86"
Cohesion: 0.33
Nodes (3): Estimate total token cost for a request. Args: prompt: Input prompt string…, Count prompt tokens using real tokenizer or approximation., Estimate cost for a list of prompts. Args: prompts: List of prompt strings…

### Community 87 - "Community 87"
Cohesion: 0.33
Nodes (3): MockBackend, test_llmgate.py — Integration tests for LLMGate. Submits prompts including…, Fake backend that counts how many times it was called.

### Community 88 - "Community 88"
Cohesion: 0.33
Nodes (3): FakeEngine, test_llmgate_device_integration.py — Tasks 1, 3, 4, 5 wired together through…, cpu backend — mimics orian_infer.Engine's minimal interface.

### Community 89 - "Community 89"
Cohesion: 0.60
Nodes (4): main(), cache_savings.py — Simulate cache savings on a realistic prompt corpus.…, _simple_similarity(), simulate_corpus()

### Community 90 - "Community 90"
Cohesion: 0.40
Nodes (3): ndarray, Append new K and V tensors to the cache for a given layer. Args: layer: Layer…, Retrieve the full K and V cache for a given layer. Args: layer: Layer index…

### Community 91 - "Community 91"
Cohesion: 0.50
Nodes (3): dtype, Compute the maximum number of tokens that fit in the memory budget. Args:…, Estimate how many bytes a single token adds to the cache. Each token adds K and…

### Community 92 - "Community 92"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

## Knowledge Gaps
- **158 isolated node(s):** `MODES`, `ROLES`, `SLASH_COMMANDS`, `PROMPT_SUGGESTIONS`, `TabKey` (+153 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LLMGate` connect `Community 45` to `Community 3`, `Community 4`, `Community 70`, `Community 71`, `Community 88`, `Community 43`, `Community 14`, `Community 22`, `Community 55`, `Community 24`, `Community 25`, `Community 26`, `Community 27`, `Community 87`?**
  _High betweenness centrality (0.334) - this node is a cross-community bridge._
- **Why does `Engine` connect `Community 40` to `Community 35`, `Community 42`, `Community 13`, `Community 46`, `Community 50`, `Community 51`, `Community 55`, `Community 23`, `Community 57`, `Community 29`?**
  _High betweenness centrality (0.258) - this node is a cross-community bridge._
- **Why does `main()` connect `Community 55` to `Community 40`, `Community 45`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `KVCache` (e.g. with `Engine` and `MemoryManager`) actually correct?**
  _`KVCache` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 7 inferred relationships involving `Engine` (e.g. with `KVCache` and `MemoryManager`) actually correct?**
  _`Engine` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `ExactCache` (e.g. with `CacheWarmer` and `LLMGate`) actually correct?**
  _`ExactCache` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 13 inferred relationships involving `LLMGate` (e.g. with `live_orian_server()` and `__getattr__()`) actually correct?**
  _`LLMGate` has 13 INFERRED edges - model-reasoned connections that need verification._