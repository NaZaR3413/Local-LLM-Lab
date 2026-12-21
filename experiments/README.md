# Experiments

An experiment asks one question. Its directory keeps the reasoning, the procedure and the original run records together. A [benchmark](../benchmarks/README.md) provides a repeatable way to measure something across experiments.

## Experiment roadmap

**Next up — [002 · Task accuracy](002-task-accuracy/README.md).** Can [SmolLM2 135M Instruct](../models/smollm2/135m-instruct-q4-k-m/README.md) tell a new feature from a bug fix? The first speed trial recorded four replies. We have yet to score the model on a fixed set of changes.

### Compare models on the same laptop

Use these questions for each candidate that runs on the target hardware. The numbers identify questions, so we can run the memory check early when RAM is tight.

| Experiment | What we want to learn | Measure | Status |
| --- | --- | --- | --- |
| [001 · Inference speed](001-inference-speed/README.md) | How long do we wait for an answer? | Time one load, then measure first text, total latency and decode tokens/s for the first request and three repeats | SmolLM2 trial recorded |
| [002 · Task accuracy](002-task-accuracy/README.md) | Can the model label a change as `feat` or `fix` with instructions alone? | Correct labels out of ten, invalid replies and failed requests | Next |
| 003 · Prompt engineering | Do examples help the same model follow the instructions? | Change in accuracy, invalid replies and latency on the same cases with and without examples | Planned |
| [007 · Memory usage](../docs/architecture/model-testing.md#memory-usage) | How much RAM remains for other work? | Lowest available system RAM and peak process memory in MiB during loading and generation, plus recovery after unloading | Planned |

### Go further with selected models

Most models can stop after comparison. If a prompt already works well enough, use it directly. Consider training only for a useful task with recurring errors, enough labeled examples and a realistic training budget.

| Experiment | When to run it | How to judge it | Status |
| --- | --- | --- | --- |
| 004 · LoRA fine-tuning | A promising model still makes predictable mistakes after 003 | Train a small adapter and track validation accuracy, training time, peak memory and adapter size | Optional |
| 005 · Fine-tuning evaluation | An adapter from 004 is ready | Compare the best prompt from 003 with and without the adapter on fresh, unseen cases. Report accuracy, invalid replies, latency and memory | Optional |
| 006 · Local deployment | A model and prompt, with or without an adapter, meet the task's needs | Load the chosen files offline in a fresh process, repeat representative tasks and verify output quality, startup time and memory use | Planned for selected models |

For 003, keep the example changes separate from the scored cases. For 005, reserve a new test set before training and keep it out of prompt selection and training. See the [testing design](../docs/architecture/model-testing.md#3-design-the-comparison) for the comparison controls.

## Adding an experiment

1. Reuse the roadmap ID for a planned question. For a new question, reserve the next unused number here before creating the folder. Keep that ID stable when adding more models or repeating a run.
2. Write a README with the question, hypothesis, variable to change, controls, procedure, measurements and limitations. Add findings after collecting evidence.
3. Link to the [models](../models/README.md), [hardware](../hardware/README.md) and [benchmark suite](../benchmarks/suites/README.md) involved. Keep experiment-specific settings here. Reusable code belongs in [src](../src/README.md).
4. Link the experiment here and update its status when results are available. Put each completed or failed attempt in a new file under `results/`. Keep earlier records intact.

## What a run should capture

| Part | Details |
| --- | --- |
| Identity | Unique run ID, experiment ID, UTC timestamp, model ID, artifact digest and hardware ID |
| Reproduction | Git revision, runtime and version, benchmark and dataset versions, prompt settings, context length and seed when applicable |
| Outcome | Completion status, metrics with units, and any sanitized error or deviation from the procedure |

Use one JSON record per model and machine per attempt. Start file names with a unique run ID. When one comparison uses multiple runs, give them a shared comparison ID so they can be grouped without copying records.

Keep identifiable information and full private prompts out of published records. Link summaries back to the original run files.
