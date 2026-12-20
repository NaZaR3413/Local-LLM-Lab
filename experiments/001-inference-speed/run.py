"""Measure one first reply and three repeats with a local SmolLM2 file."""

import argparse
import hashlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import psutil
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REGISTRY = ROOT / "models/smollm2/135m-instruct-q4-k-m/model.yaml"
PROMPT = ROOT / "benchmarks/datasets/ram-and-ssd/v1.json"
ENGINE = dict(n_ctx=1024, n_threads=4, n_threads_batch=4, n_gpu_layers=0)
REQUEST = dict(max_tokens=96, seed=42, temperature=0.0, stream=True)


def decode_rate(steps, ms):
    return round(1000 * steps / ms, 2) if ms and ms > 0 and steps > 0 else None


def read_reply(chunks, started, now=perf_counter):
    parts = []
    first_text_ms = None
    reason = None
    for chunk in chunks:
        choice = chunk["choices"][0]
        piece = choice["delta"].get("content") or ""
        if first_text_ms is None and piece.strip():
            first_text_ms = round((now() - started) * 1000, 3)
        parts.append(piece)
        reason = choice.get("finish_reason") or reason
    total_ms = round((now() - started) * 1000, 3)
    if first_text_ms is None:
        raise ValueError("empty response")
    return {
        "first_text_ms": first_text_ms, "total_ms": total_ms,
        "text": "".join(parts), "finish_reason": reason,
    }


def measure(llm, messages):
    import llama_cpp

    # Keep the weights resident, but force a full prompt evaluation each time.
    llm.reset()
    llama_cpp.llama_perf_context_reset(llm.ctx)
    started = perf_counter()
    chunks = llm.create_chat_completion(messages=messages, **REQUEST)
    reply = read_reply(chunks, started)
    stats = llama_cpp.llama_perf_context(llm.ctx)
    return {
        **reply,
        "prompt_tokens": stats.n_p_eval,
        "prompt_ms": stats.t_p_eval_ms,
        "decode_steps": stats.n_eval,
        "decode_ms": stats.t_eval_ms,
        "decode_tokens_per_s": decode_rate(stats.n_eval, stats.t_eval_ms),
    }


def git_head():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def save_record(directory, record):
    path = directory / (record["run_id"] + ".json")
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(record, out, indent=2, ensure_ascii=False, allow_nan=False)
        out.write("\n")
    print(f"{path.name}  {record['phase']}  {record['status']}", flush=True)


def run_trial(args, model):
    import llama_cpp

    args.output.mkdir(parents=True, exist_ok=True)
    dataset = json.loads(PROMPT.read_text(encoding="utf-8"))
    comparison_id = uuid4().hex
    source = Path(__file__).read_text(encoding="utf-8").encode("utf-8")
    common = {
        "experiment_id": HERE.name, "comparison_id": comparison_id,
        "git_head": git_head(), "runner_sha256": hashlib.sha256(source).hexdigest(),
        "model_id": model["id"], "model_sha256": model["sha256"],
        "hardware_id": args.hardware_id,
        "python": platform.python_version(), "llama_cpp_python": llama_cpp.__version__,
        "suite": "local-response-v1", "dataset": dataset,
        "engine": ENGINE, "request": REQUEST, "reuse_prompt_prefix": False,
    }
    llm = None
    try:
        for index, phase in enumerate(("first", "warm", "warm", "warm"), start=1):
            battery = psutil.sensors_battery()
            record = {
                **common, "run_id": f"{comparison_id}-{index:02d}", "phase": phase,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "available_ram_mib": round(psutil.virtual_memory().available / 2**20, 1),
                "plugged_in": battery.power_plugged if battery else None,
                "load_ms": None,
            }
            try:
                if llm is None:
                    started = perf_counter()
                    llm = llama_cpp.Llama(
                        model_path=str(args.model), **ENGINE, verbose=False, no_perf=False
                    )
                    record["load_ms"] = round((perf_counter() - started) * 1000, 3)
                record.update(measure(llm, dataset["messages"]))
                record["status"] = "ok"
            except Exception as exc:
                # Do not persist exception messages containing private local paths.
                stage = "load" if llm is None else "generate"
                record.update(status="failed", stage=stage, error=type(exc).__name__)
                save_record(args.output, record)
                raise
            save_record(args.output, record)
    finally:
        if llm is not None:
            llm.close()


def main():
    model = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path,
                        default=ROOT / ".local" / "weights" / model["filename"])
    parser.add_argument("--output", type=Path, default=ROOT / ".local" / "runs" / HERE.name)
    parser.add_argument("--hardware-id", default="unprofiled", help="Anonymous profile ID")
    args = parser.parse_args()
    if not args.model.is_file():
        parser.error(f"Supply --model with the downloaded file. Missing {args.model.name}")
    with args.model.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    if digest != model["sha256"]:
        parser.error(f"SHA-256 mismatch for {args.model.name}. Check the pinned revision.")
    run_trial(args, model)


if __name__ == "__main__":
    main()
