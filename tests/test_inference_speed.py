"""Unit tests run offline. Set LAB_TEST_MODEL to include a live CPU trial."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from time import perf_counter
from pathlib import Path

EXPERIMENT = Path(__file__).resolve().parents[1] / "experiments" / "001-inference-speed"
sys.path.insert(0, str(EXPERIMENT))
import run as trial


class TimingTests(unittest.TestCase):
    def test_rate_uses_only_decoded_tokens_and_decode_milliseconds(self):
        self.assertEqual(trial.decode_rate(3, 250), 12.0)

    def test_no_rate_for_missing_or_invalid_duration(self):
        for ms in (None, 0, -1):
            with self.subTest(ms=ms):
                self.assertIsNone(trial.decode_rate(10, ms))

    def test_time_to_text_skips_header_and_whitespace(self):
        times = iter([0.001, 0.002, 0.008, 0.020, 0.030])
        elapsed = [0.0]

        def stream():
            for delta, reason in [({"role": "assistant"}, None), ({"content": " "}, None),
                                  ({"content": "Hello"}, None), ({"content": "!"}, None),
                                  ({}, "stop")]:
                elapsed[0] = next(times)
                yield {"choices": [{"delta": delta, "finish_reason": reason}]}

        reply = trial.read_reply(stream(), 0, now=lambda: elapsed[0])
        self.assertEqual(reply["first_text_ms"], 8.0)
        self.assertEqual(reply["total_ms"], 30.0)
        self.assertEqual(reply["text"], " Hello!")
        self.assertEqual(reply["finish_reason"], "stop")

    def test_empty_response_is_a_failure(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            trial.read_reply([], perf_counter())

    def test_limit_is_preserved_for_truncated_output(self):
        chunks = [{"choices": [{"delta": {"content": "Two"}, "finish_reason": "length"}]}]
        self.assertEqual(trial.read_reply(chunks, perf_counter())["finish_reason"], "length")


@unittest.skipUnless(os.environ.get("LAB_TEST_MODEL"), "set LAB_TEST_MODEL to a GGUF path")
class LocalModelTests(unittest.TestCase):
    def test_four_independent_requests_share_a_comparison(self):
        model = Path(os.environ["LAB_TEST_MODEL"]).resolve()
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [sys.executable, EXPERIMENT / "run.py", "--model", model, "--output", tmp],
                cwd=tmp, check=True,
            )
            files = sorted(Path(tmp).glob("*.json"))
            records = [json.loads(f.read_text(encoding="utf-8")) for f in files]
            self.assertEqual([r["phase"] for r in records], ["first", "warm", "warm", "warm"])
            self.assertEqual(len({r["comparison_id"] for r in records}), 1)
            self.assertGreater(records[0]["load_ms"], 0)
            self.assertTrue(all(r["load_ms"] is None for r in records[1:]))
            for path, result in zip(files, records):
                self.assertEqual(result["run_id"], path.stem)
                self.assertEqual(result["status"], "ok")
                self.assertTrue(result["text"].strip())
                self.assertLessEqual(0, result["first_text_ms"])
                self.assertLessEqual(result["first_text_ms"], result["total_ms"])
                self.assertGreater(result["prompt_tokens"], 1)
                self.assertEqual(result["prompt_tokens"], records[0]["prompt_tokens"])
                self.assertEqual(result["decode_tokens_per_s"], trial.decode_rate(
                    result["decode_steps"], result["decode_ms"]))


class PreflightTests(unittest.TestCase):
    def test_wrong_weights_are_rejected_before_inference(self):
        with tempfile.TemporaryDirectory() as tmp:
            gguf = Path(tmp) / "wrong.gguf"
            gguf.write_bytes(b"GGUF incomplete")
            result = subprocess.run(
                [sys.executable, EXPERIMENT / "run.py", "--model", gguf],
                cwd=tmp, capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("SHA-256 mismatch", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_missing_weights_explain_how_to_supply_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.gguf"
            result = subprocess.run(
                [sys.executable, EXPERIMENT / "run.py", "--model", missing],
                cwd=tmp, capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--model", result.stderr)
            self.assertIn("missing.gguf", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
