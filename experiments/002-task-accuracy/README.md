# 002 · Can a local model distinguish a feature from a bug fix?

**SmolLM2 scored 1/10 (10%).** The model produced one usable label, which was correct. The other nine replies broke the single-label rule. All ten requests completed. This trial measures whether a program could use the reply directly. It tells us little about how well the model could classify changes if it always returned a valid label.

**Hypothesis.** With instructions alone, [SmolLM2 135M Instruct Q4_K_M](../../models/smollm2/135m-instruct-q4-k-m/README.md) on [machine-01](../../hardware/machine-01.yaml) would beat the 5/10 score of always predicting the same label. The result fell below that baseline.

## How to reproduce the score

From the repository root, run this in PowerShell using the [experiment environment](../001-inference-speed/README.md#setup-on-windows). Scoring saved replies needs only Python and reads the files without loading the GGUF.

```powershell
.\.venv\Scripts\python.exe experiments/002-task-accuracy/evaluate.py --score experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b
```

To collect ten **new** replies, use the command below on the original laptop. For a different machine, omit `--hardware-id` or supply its own [profile](../../hardware/README.md). If necessary, pass `--model` with the path to the same registered GGUF.

```powershell
.\.venv\Scripts\python.exe experiments/002-task-accuracy/evaluate.py --hardware-id machine-01
```

The [runner](evaluate.py) verifies the model digest, writes one JSON file per attempt into a fresh `.local/runs/002-task-accuracy/<comparison-id>/` folder and scores the saved replies. Reuse that folder with `--score` to inspect the answers again. The original records identify the planning commit in `git_head`. The runner was still under review, so `runner_sha256` identifies the exact source with LF line endings.

## How the data and scoring work

The [ten cases](../../benchmarks/datasets/software-changes/v1/cases.json) pair a new capability and a correction across five topics. Each description fills the same [prompt](../../benchmarks/suites/change-classification/prompt-v1.txt) in a fresh chat. The [answer key](../../benchmarks/datasets/software-changes/v1/answers.json) stays out of the prompt.

The [scoring rules](../../benchmarks/suites/change-classification/README.md#scoring) give one point only for the correct label after trimming whitespace and lowercasing. Each case counts once, including failures. The [CPU and chat settings](../../benchmarks/suites/change-classification/README.md#procedure) match the speed trial except for a 16-token output limit. Only the prompt asks for a single label. There are no worked examples, retries or grammar rules that force a valid reply.

## Observations

| Expected | Correct | Wrong label | Invalid format | Request failed |
| --- | ---: | ---: | ---: | ---: |
| `feat` | 1/5 | 0 | 4 | 0 |
| `fix` | 0/5 | 0 | 5 | 0 |
| **All** | **1/10** | **0** | **9** | **0** |

Open any case to read its original response, latency and finish reason.

| Record | Expected | Outcome | What happened |
| --- | --- | --- | --- |
| [01 · Calendar recurrence](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-01.json) | `feat` | Invalid | Started with `Fix:` and continued the description. Hit the token limit. |
| [02 · Exact filename search](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-02.json) | `fix` | Invalid | Echoed part of the change. Hit the token limit. |
| [03 · Double shipping charge](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-03.json) | `fix` | Invalid | Repeated the instruction. |
| [04 · Private notes](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-04.json) | `feat` | Invalid | Repeated the change. |
| [05 · Paused countdown](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-05.json) | `fix` | Invalid | Repeated the instruction. |
| [06 · Size filter](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-06.json) | `feat` | Correct | Returned `feat`. |
| [07 · Lost reading position](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-07.json) | `fix` | Invalid | Repeated the instruction. |
| [08 · Split payment](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-08.json) | `feat` | Invalid | Repeated the instruction. |
| [09 · Per-preset sounds](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-09.json) | `feat` | Invalid | Repeated the change. |
| [10 · Duplicate event](results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-10.json) | `fix` | Invalid | Repeated the instruction. |

Five replies repeated the instruction to return a label. Two hit the length limit. One case changes this score by ten percentage points, so treat these ten synthetic examples as a small diagnostic.

## Next comparison

In 003, add one new example of each class to the prompt. Keep the cases, chat interface, settings and grading unchanged. Compare both the number of valid labels and the number of correct answers. Once these cases inform prompt selection, reserve fresh examples for evaluating any future adapter.

[Experiment roadmap](../README.md#experiment-roadmap) · [Testing design](../../docs/architecture/model-testing.md#task-accuracy-and-prompt-engineering)
