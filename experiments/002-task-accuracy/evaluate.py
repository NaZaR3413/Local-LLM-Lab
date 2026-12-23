"""Classify ten software changes with a local GGUF and score a complete batch."""

import argparse
import hashlib
import json
import platform
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from uuid import uuid4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "benchmarks/datasets/software-changes/v1"
PROMPT = ROOT / "benchmarks/suites/change-classification/prompt-v1.txt"
REGISTRY = ROOT / "models/smollm2/135m-instruct-q4-k-m/model.yaml"
ENGINE = dict(n_ctx=1024, n_threads=4, n_threads_batch=4, n_gpu_layers=0)
REQUEST = dict(max_tokens=16, seed=42, temperature=0.0, stream=True)
LABELS = ("feat", "fix")


def validate(cases, key):
    ids = [case["id"] for case in cases]
    if len(ids) != 10 or len(set(ids)) != 10 or set(ids) != set(key):
        raise ValueError("Expected ten unique case IDs matching the answer key")
    if Counter(key.values()) != {"feat": 5, "fix": 5}:
        raise ValueError("Expected five examples of each label")
    descriptions = {case["description"].strip().lower() for case in cases}
    if "" in descriptions or len(descriptions) != 10:
        raise ValueError("Descriptions must be nonempty and distinct")


def load_inputs():
    cases = json.loads((DATA / "cases.json").read_text(encoding="utf-8"))
    key = json.loads((DATA / "answers.json").read_text(encoding="utf-8"))
    validate(cases, key)
    return cases, key


def ask(llm, template, description):
    message = {"role": "user", "content": template.format(description=description)}
    result = {"text": "", "finish_reason": None, "status": "ok"}
    started = None
    try:
        llm.reset()
        started = perf_counter()
        for chunk in llm.create_chat_completion(messages=[message], **REQUEST):
            choice = chunk["choices"][0]
            result["text"] += choice["delta"].get("content") or ""
            if choice.get("finish_reason"):
                result["finish_reason"] = choice["finish_reason"]
    except Exception as exc:
        # Retain the attempt without writing private paths from native errors.
        result.update(status="failed", error=type(exc).__name__)
    result["total_ms"] = round((perf_counter() - started) * 1000, 3) if started else None
    return result


def grade(text, expected):
    label = text.strip().lower()
    if label not in LABELS:
        return "invalid"
    return "correct" if label == expected else "wrong"


def outcome(record, key):
    if record["status"] == "failed":
        return "failed"
    return grade(record["text"], key[record["case_id"]])


def summarize(records, key):
    ids = [record["case_id"] for record in records]
    if len(ids) != len(key) or set(ids) != set(key):
        raise ValueError("Scoring requires exactly one attempt per case")
    counts = Counter()
    by_class = dict.fromkeys(LABELS, 0)
    for record in records:
        result = outcome(record, key)
        counts[result] += 1
        if result == "correct":
            by_class[key[record["case_id"]]] += 1
    return {
        "total": len(key), "accuracy": counts["correct"] / len(key),
        "correct": counts["correct"], "wrong": counts["wrong"],
        "invalid": counts["invalid"], "failed": counts["failed"],
        "by_class": by_class,
    }


def dataset_digest(cases, key):
    # Ignore differences in JSON indentation and line endings across machines.
    data = json.dumps([cases, key], sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def read_batch(folder, digest):
    records = [json.loads(path.read_text(encoding="utf-8"))
               for path in sorted(folder.glob("*.json"))]
    if len({r["comparison_id"] for r in records}) != 1:
        raise ValueError("Select a folder containing exactly one comparison")
    if any(r["experiment_id"] != HERE.name or r["dataset_sha256"] != digest for r in records):
        raise ValueError("Wrong experiment or dataset version")
    return records


def run_batch(args, cases, digest):
    import yaml

    model = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
    path = args.model or ROOT / ".local" / "weights" / model["filename"]
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != model["sha256"]:
            raise ValueError("SHA-256 mismatch for the registered SmolLM2 model")

    import llama_cpp

    template = PROMPT.read_text(encoding="utf-8").strip()
    comparison_id = uuid4().hex
    folder = ROOT / ".local" / "runs" / HERE.name / comparison_id
    folder.mkdir(parents=True, exist_ok=False)
    print(f"Records in {folder.relative_to(ROOT)}")
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    common = {
        "experiment_id": HERE.name, "comparison_id": comparison_id, "git_head": commit,
        "runner_sha256": hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest(),
        "model_id": model["id"], "model_sha256": model["sha256"], "hardware_id": args.hardware_id,
        "python": platform.python_version(), "llama_cpp_python": llama_cpp.__version__,
        "dataset": "software-changes-v1", "dataset_sha256": digest,
        "suite": "change-classification-v1", "prompt_template": template,
        "engine": ENGINE, "request": REQUEST, "reuse_prompt_prefix": False,
    }
    llm = llama_cpp.Llama(model_path=str(path), **ENGINE, verbose=False)
    try:
        for case in cases:
            run_id = f"{comparison_id}-{case['id']}"
            record = {
                **common, "case_id": case["id"], "run_id": run_id,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                **ask(llm, template, case["description"]),
            }
            with (folder / f"{run_id}.json").open("x", encoding="utf-8", newline="\n") as out:
                json.dump(record, out, indent=2, ensure_ascii=False, allow_nan=False)
                out.write("\n")
    finally:
        llm.close()
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--score", type=Path, help="Score one saved folder without loading a model")
    mode.add_argument("--model", type=Path, help="Path to the registered GGUF")
    parser.add_argument("--hardware-id", default="unprofiled", help="Anonymous profile ID")
    args = parser.parse_args()
    cases, key = load_inputs()
    digest = dataset_digest(cases, key)
    try:
        folder = args.score or run_batch(args, cases, digest)
        records = read_batch(folder, digest)
        result = summarize(records, key)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    for record in records:
        case_id = record["case_id"]
        print(f"{case_id}  expected {key[case_id]:4}  {outcome(record, key):7}  {ascii(record['text'])}")
    print(f"Accuracy {result['correct']}/{result['total']} ({result['accuracy']:.0%})")
    print("  ".join(f"{label} {result['by_class'][label]}/5" for label in LABELS))
    print(f"Wrong label {result['wrong']}  Invalid {result['invalid']}  Failed {result['failed']}")


if __name__ == "__main__":
    main()
