# Experiments

An experiment asks one question. Its directory keeps the reasoning, the procedure and the original run records together. A [benchmark](../benchmarks/README.md) provides a repeatable way to measure something across experiments.

- [001 · Inference speed](001-inference-speed/README.md) measures the wait for the first reply and three repeats on a laptop CPU.

See the [testing design](../docs/architecture/model-testing.md#3-design-the-comparison) for the proposed follow-up comparisons.

## Adding an experiment

1. Pick the next unused number and a short descriptive name, starting with `001`. Keep that ID stable when adding more models or repeating a run.
2. Write a README with the question, hypothesis, variable to change, controls, procedure, measurements and limitations. Add findings after collecting evidence.
3. Link to the [models](../models/README.md), [hardware](../hardware/README.md) and [benchmark suite](../benchmarks/suites/README.md) involved. Keep experiment-specific settings here. Reusable code belongs in [src](../src/README.md).
4. Add a link to the experiment on this page. Put each completed or failed attempt in a new file under `results/`. Keep earlier records intact.

## What a run should capture

| Part | Details |
| --- | --- |
| Identity | Unique run ID, experiment ID, UTC timestamp, model ID, artifact digest and hardware ID |
| Reproduction | Git revision, runtime and version, benchmark and dataset versions, prompt settings, context length and seed when applicable |
| Outcome | Completion status, metrics with units, and any sanitized error or deviation from the procedure |

Use one JSON record per model and machine per attempt. Start file names with a unique run ID. When one comparison uses multiple runs, give them a shared comparison ID so they can be grouped without copying records.

Keep identifiable information and full private prompts out of published records. Link summaries back to the original run files.
