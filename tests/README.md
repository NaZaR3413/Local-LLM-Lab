# Software tests

Use this folder to verify that the lab's own software behaves as expected. The [benchmark suites](../benchmarks/suites/README.md) measure model performance.

Start with small, deterministic checks that can run without an installed model. Useful cases include converting durations to tokens per second, handling an unavailable runtime and matching a run to the correct model.

Keep synthetic responses and small fixtures alongside the tests that use them. Separate checks that require a running model or second machine and document their prerequisites when added.

## Inference timing

Use the [experiment environment](../experiments/001-inference-speed/README.md#setup-on-windows) and run from the repository root in PowerShell. The default checks use synthetic streams and tiny temporary files. One integration test is skipped unless you set `LAB_TEST_MODEL`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

To also run a real four-request trial in a temporary folder, supply the local GGUF path. This leaves the reviewed records untouched.

```powershell
$env:LAB_TEST_MODEL = (Resolve-Path '.local/weights/SmolLM2-135M-Instruct-Q4_K_M.gguf').Path
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Remove-Item Env:LAB_TEST_MODEL
```

## Task accuracy

The default test command also checks the [classification trial](../experiments/002-task-accuracy/README.md). These checks cover balance, case IDs, prompt construction, scoring, failed requests, offline replay and rejection of incorrect weights. To confirm the actual baseline without generating new replies, [score the saved comparison](../experiments/002-task-accuracy/README.md#how-to-reproduce-the-score).

[Project overview](../README.md)
