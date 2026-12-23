"""Offline checks for the ten-case change classification benchmark."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

EXPERIMENT = Path(__file__).resolve().parents[1] / "experiments" / "002-task-accuracy"
sys.path.insert(0, str(EXPERIMENT))
import evaluate as trial


class DatasetTests(unittest.TestCase):
    def test_cases_are_balanced_and_do_not_embed_answers(self):
        cases, key = trial.load_inputs()
        self.assertEqual(len(cases), 10)
        self.assertEqual(set(key), {case["id"] for case in cases})
        self.assertCountEqual(key.values(), ["feat"] * 5 + ["fix"] * 5)
        for case in cases:
            self.assertEqual(set(case), {"id", "description"})
            self.assertNotRegex(case["description"].lower(), r"\b(?:feat|feature|fix|bug)\b")

    def test_reject_mismatched_or_duplicate_ids_and_unbalanced_keys(self):
        cases, key = trial.load_inputs()
        first = cases[0]["id"]
        for data, answers in [
            (cases, {k: v for k, v in key.items() if k != first}),
            (cases[1:] + [cases[1]], key),
            (cases, {**key, first: "fix" if key[first] == "feat" else "feat"}),
        ]:
            with self.assertRaises(ValueError):
                trial.validate(data, answers)


class BatchTests(unittest.TestCase):
    def test_score_existing_answers_without_running_the_model(self):
        cases, key = trial.load_inputs()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for case_id in key:
                record = {
                    "case_id": case_id, "status": "ok", "text": "fix",
                    "comparison_id": "example", "experiment_id": EXPERIMENT.name,
                    "dataset_sha256": trial.dataset_digest(cases, key),
                }
                (folder / f"{case_id}.json").write_text(json.dumps(record), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, EXPERIMENT / "evaluate.py", "--score", folder],
                cwd=temp, text=True, capture_output=True, check=True,
            )
            self.assertIn("5/10 (50%)", result.stdout)
            self.assertIn("feat 0/5", result.stdout)
            self.assertIn("fix 5/5", result.stdout)
            record["comparison_id"] = "another-batch"
            (folder / f"{case_id}.json").write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaises(ValueError):
                trial.read_batch(folder, trial.dataset_digest(cases, key))

    def test_wrong_model_is_rejected_before_inference(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "wrong.gguf"
            path.write_bytes(b"wrong")
            result = subprocess.run(
                [sys.executable, EXPERIMENT / "evaluate.py", "--model", path],
                cwd=temp, text=True, capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("SHA-256 mismatch", result.stderr)


class RequestTests(unittest.TestCase):
    def test_only_description_is_inserted_and_history_is_reset_between_cases(self):
        llm = Mock()
        llm.create_chat_completion.return_value = [
            {"choices": [{"delta": {"role": "assistant"}, "finish_reason": None}]},
            {"choices": [{"delta": {"content": " Fe"}, "finish_reason": None}]},
            {"choices": [{"delta": {"content": "at\n"}, "finish_reason": "stop"}]},
        ]
        template = trial.PROMPT.read_text(encoding="utf-8").strip()
        cases, _ = trial.load_inputs()
        for case in cases:
            record = trial.ask(llm, template, case["description"])
            self.assertEqual(record["text"], " Feat\n")
            self.assertEqual(record["finish_reason"], "stop")
            self.assertEqual(record["status"], "ok")
            args = llm.create_chat_completion.call_args.kwargs
            self.assertEqual(args["messages"], [{
                "role": "user", "content": template.replace("{description}", case["description"])
            }])
            self.assertEqual(args["max_tokens"], 16)
            self.assertEqual(args["temperature"], 0.0)
            self.assertEqual(args["seed"], 42)
        self.assertEqual(llm.reset.call_count, 10)

    def test_failed_request_is_sanitized_and_distinct_from_empty_reply(self):
        llm = Mock()
        llm.create_chat_completion.return_value = []
        empty = trial.ask(llm, "{description}", "case")
        self.assertEqual(trial.grade(empty["text"], "fix"), "invalid")
        llm.create_chat_completion.side_effect = RuntimeError("sensitive detail")
        failed = trial.ask(llm, "{description}", "case")
        self.assertEqual(failed["status"], "failed")
        self.assertEqual(failed["error"], "RuntimeError")
        self.assertNotIn("sensitive detail", str(failed))


class ScoringTests(unittest.TestCase):
    def test_normalize_only_case_and_surrounding_whitespace(self):
        self.assertEqual(trial.grade("  FeAT\n", "feat"), "correct")
        self.assertEqual(trial.grade("fix", "feat"), "wrong")
        for text in ("", "   ", "feat.", "feat or fix", "fix because it broke", "feature"):
            with self.subTest(text=text):
                self.assertEqual(trial.grade(text, "feat"), "invalid")

    def test_constant_guess_scores_half_and_fails_on_one_class(self):
        _, key = trial.load_inputs()
        records = [{"case_id": k, "status": "ok", "text": "feat"} for k in key]
        result = trial.summarize(records, key)
        self.assertEqual(result["accuracy"], 0.5)
        self.assertEqual(result["by_class"], {"feat": 5, "fix": 0})

    def test_invalid_and_failed_cases_stay_in_denominator(self):
        _, key = trial.load_inputs()
        records = [{"case_id": k, "status": "ok", "text": label} for k, label in key.items()]
        records[1]["text"] = "I think it is a fix"
        records[2].update(status="failed", text=None)
        result = trial.summarize(records, key)
        self.assertEqual(result["accuracy"], 0.8)
        self.assertEqual(result["invalid"], 1)
        self.assertEqual(result["failed"], 1)

    def test_never_report_a_partial_or_duplicate_batch_as_complete(self):
        _, key = trial.load_inputs()
        records = [{"case_id": k, "status": "ok", "text": label} for k, label in key.items()]
        for batch in (records[:-1], records[:-1] + [records[0]], records + [records[0]]):
            with self.assertRaises(ValueError):
                trial.summarize(batch, key)
