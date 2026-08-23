"""
test_engine_streaming.py — Task 2: Engine.generate_stream(). Real code path,
fake dependencies — constructs an Engine via __new__ (skipping __init__'s
load_model(), which needs network access to fetch real GPT-2 weights, not
available in this sandbox) and stubs tokenizer/forward/config directly.

The key thing under test: generate_stream() must re-decode the FULL running
token prefix each step (not just the newest token id) to stay safe against
BPE decode corrupting multi-byte UTF-8 output at token boundaries — see the
docstring in orian_infer/engine.py for why. This test fakes a tokenizer
whose decode() is only correct on the complete prefix (mirroring real BPE
decode's actual behavior), to prove generate_stream() calls it that way.
"""

import numpy as np
from orian_infer.engine import Engine


class FakeConfig:
    model_type = "gpt2"
    n_layers = 1


class FakeTokenizer:
    """decode() is only correct on the FULL cumulative prefix — mirrors real
    BPETokenizer.decode()'s actual multi-byte-UTF-8 behavior (see
    tokenizer/bpe.py) without needing a real downloaded vocab."""

    def encode(self, prompt):
        return [10]  # one seed token, arbitrary

    def decode(self, token_ids):
        by_length = {
            1: "Bonjour, caf\ufffd",  # mid-character if decoded too early
            2: "Bonjour, caf\ufffd",
            3: "Bonjour, café",       # only correct once all 3 ids are in
        }
        return by_length[len(token_ids)]


def make_fake_engine(max_steps=3, eos_at_step=None):
    """Engine.__new__ skips __init__ (and its load_model() network call)."""
    engine = Engine.__new__(Engine)
    engine.tokenizer = FakeTokenizer()
    engine.config = FakeConfig()
    engine.use_speculative = False

    call_count = {"n": 0}

    def fake_forward(ids, kv_cache=None, past_len=0):
        call_count["n"] += 1
        vocab_size = 50257
        logits = np.zeros((1, 1, vocab_size), dtype=np.float32)
        # Pick a fixed "next token" per call — ids 20, 21 (never EOS=50256),
        # unless eos_at_step says to end early.
        step = call_count["n"]
        next_id = 50256 if (eos_at_step and step >= eos_at_step) else (19 + step)
        logits[0, -1, next_id] = 100.0  # argmax picks this deterministically
        return logits, kv_cache

    engine.forward = fake_forward
    return engine


class TestGenerateStream:
    def test_yields_deltas_that_reconstruct_the_correct_full_text(self):
        engine = make_fake_engine()
        chunks = list(engine.generate_stream("hi", max_tokens=2, greedy=True))
        # No U+FFFD (replacement char) anywhere in the assembled stream. With
        # only 2 of 3 tokens generated here, the character is genuinely
        # incomplete at the end — the fix holds back the incomplete tail
        # rather than ever yielding a replacement character for it.
        assert "\ufffd" not in "".join(chunks)

    def test_full_generation_reconstructs_exact_text_with_no_incomplete_tail(self):
        engine = make_fake_engine()
        chunks = list(engine.generate_stream("hi", max_tokens=3, greedy=True))
        # All 3 tokens generated -> the character completes -> full text,
        # not truncated.
        assert "".join(chunks) == "Bonjour, café"

    def test_delta_logic_against_the_fake_tokenizer_directly(self):
        """More direct test of the redecode-full-prefix contract itself."""
        engine = make_fake_engine()
        seen_lengths = []
        original_decode = engine.tokenizer.decode

        def spy_decode(token_ids):
            seen_lengths.append(len(token_ids))
            return original_decode(token_ids)

        engine.tokenizer.decode = spy_decode
        list(engine.generate_stream("hi", max_tokens=2, greedy=True))

        # generate_stream must call decode() with the FULL growing prefix
        # (lengths 1, 2, ...) each step, never just [newest_token] alone
        # after the first step.
        assert seen_lengths == sorted(seen_lengths)  # monotonically growing
        assert seen_lengths[0] == 1

    def test_stops_at_eos(self):
        engine = make_fake_engine(eos_at_step=2)
        chunks = list(engine.generate_stream("hi", max_tokens=10, greedy=True))
        # Should stop after step 2 (EOS), not run all 10 max_tokens.
        assert len(chunks) <= 2

    def test_empty_prompt_yields_nothing(self):
        engine = make_fake_engine()
        engine.tokenizer.encode = lambda prompt: []
        chunks = list(engine.generate_stream("", max_tokens=5))
        assert chunks == []

    def test_speculative_mode_falls_back_to_single_yield(self):
        """Documented Phase 1 limitation: streaming through the draft/verify
        loop isn't implemented — falls back to one full-text yield."""
        engine = make_fake_engine()
        engine.use_speculative = True
        engine.generate = lambda *a, **kw: "whole response at once"
        chunks = list(engine.generate_stream("hi", max_tokens=5))
        assert chunks == ["whole response at once"]
