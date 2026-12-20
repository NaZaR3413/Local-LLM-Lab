# How we test a local model

**Initial design.** The lab starts with a question, runs the same procedure on one or more model variants, and keeps each result with its experiment. The catalog and history pages help readers find that evidence. This document describes the proposed workflow. It contains no benchmark results.

## Where each decision lives

| Question | Place to record the answer |
| --- | --- |
| Which model did we use? | [Model catalog](../../models/README.md) — one folder per family and variant, with source and configuration details |
| What did we want to learn? | [Experiments](../../experiments/README.md) — one numbered folder per question, with a method, findings and limitations |
| How did we measure it? | [Benchmarks](../../benchmarks/README.md) — reusable inputs, procedures and scoring rules |
| What did it run on? | [Hardware](../../hardware/README.md) — a stable, anonymous profile for each machine configuration |
| What happened on one attempt? | A single record in `experiments/<experiment-id>/results/` |

An experiment can compare several models. One model can appear in many experiments. A run connects the two through its experiment ID and model ID, so we only store its measurements once.

## 1. Choose a candidate

The [first trial](../../experiments/001-inference-speed/README.md) uses a local GGUF file through `llama-cpp-python`. The other candidates are suggestions for an 8 GB laptop. Their catalog tags are examples. Select and verify an exact artifact before comparing any variant.

| Candidate | Artifact or reference | Why try it? |
| --- | --- | --- |
| SmolLM2 135M Instruct | [Q4_K_M GGUF](../../models/smollm2/135m-instruct-q4-k-m/model.yaml) | Check that a small model loads, answers a short prompt and unloads. |
| SmolLM2 360M Instruct | [smollm2:360m-instruct-q4_K_M](https://ollama.com/library/smollm2:360m-instruct-q4_K_M) | Change parameter count within the same family while keeping Q4_K_M quantization. |
| Qwen2.5 0.5B Instruct | [qwen2.5:0.5b](https://ollama.com/library/qwen2.5:0.5b) | Try a second family on the same tasks. Differences may reflect both model size and training. |

## 2. Register a variant when testing starts

1. Choose a stable ID that includes family, parameter count, tuning and quantization. For example, `smollm2-135m-instruct-q4-k-m` identifies a particular variant. Give a different quantization its own ID.
2. Follow the [catalog instructions](../../models/README.md#adding-a-model). Record the exact revision and filename or runtime tag, source, license and model details in `models/<family>/<variant>/model.yaml`. Keep setup notes and a history section in the adjacent README.
3. Store the weights in the runtime's local storage. Record the digest of the installed artifact on every run. A provider can change what a tag points to over time.
4. On the target machine, send a short prompt and check that the model responds and unloads. Record any problems before comparing performance. A successful response only establishes that the setup works.

## 3. Design the comparison

Write down the question, what will change, and what will stay fixed before collecting results. Reuse an existing experiment when adding a model to the same question. Start a new experiment when the question changes.

For an initial comparison, run one model at a time on the same machine. Keep the prompt set, runtime version, context length, output limit, sampling settings and CPU thread count fixed. Record any deviation, including a smaller context needed to fit a model in memory.

### First question · How quickly does the model respond?

Use a prompt that invites a paragraph so generation lasts long enough to measure. Start with the model unloaded. Time the first request separately, then make at least three requests with the model still loaded. Unload it before switching variants.

- Record model load time, elapsed time to the first nonempty streamed text, and total request time in milliseconds. Leave first-token latency unavailable if the client did not stream the response.
- Define the rate in the suite and preserve both inputs. For [local response timing](../../benchmarks/suites/local-response/README.md), divide single-token decode evaluations by decode time in seconds. If the duration is missing or zero, mark the rate unavailable.
- Compare median warm latency and generation speed. Report the initial request separately. Note failures and truncated answers.

### Second question · How much memory remains available?

Record available system RAM before loading the model. Sample at a fixed interval during loading, idle time and generation. Measure again after unloading and record how long you waited.

- Record memory in MiB and the sampling interval in milliseconds. Report the lowest observed available memory in each phase and its change from baseline.
- Keep process or runtime memory figures separate from system-wide figures. Background applications can change the latter. Record the tool and scope of each measurement.
- If the machine runs out of memory, preserve the failed attempt. Give a retry with different settings a new run ID.

### Follow-up question · Does a faster model still answer correctly?

Try the same ten synthetic change descriptions on each model, with five features and five bug fixes. Hide the expected labels. Ask for exactly `feat` or `fix`. After trimming whitespace and lowercasing, score any other answer as invalid and incorrect. A constant guess scores five out of ten. Report failed requests separately and keep the denominator visible. These short responses are useful for checking quality. Use longer responses to measure generation speed.

## 4. Save the evidence and update the history

Create one JSON file per attempt using the [common run fields](../../experiments/README.md#what-a-run-should-capture). Each attempt gets a new run ID, including repeats and failures. Use the same comparison ID across related attempts. Record the Git revision and exact inputs used so someone can rerun the experiment.

For example, a speed comparison of two variants with one initial request and three warm requests each produces **eight run records in one experiment folder**. Each model page links to its own four records. The experiment README explains the comparison and links to the evidence.

Until the [index generator](../../scripts/README.md#planned-model-history-generator) exists, maintain relative links under the variant's **Experiment history** heading by hand. Keep notes outside the marked block. The future generator can rebuild this block by matching the model ID against run records and grouping the links by experiment.

```markdown
<!-- AUTO-GENERATED:START -->

No runs recorded.

<!-- AUTO-GENERATED:END -->
```

Before publishing, verify that links resolve and each run points to the correct variant and anonymous hardware profile. Keep observed results distinct from planned work. Remove private inputs, credentials and hostnames from shared records. Keep local logs and downloaded weights outside Git.

[Architecture](README.md) · [Project overview](../../README.md)
