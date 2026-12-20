# 001 · How quickly does SmolLM2 respond on a laptop CPU?

On [machine-01](../../hardware/machine-01.yaml), [SmolLM2 135M Instruct Q4_K_M](../../models/smollm2/135m-instruct-q4-k-m/README.md) completed four replies in under a second each after loading. The first visible text arrived sooner on the median repeat. Total response time varied enough that this trial gives no clear advantage to repeats.

## Try it again

From the repository root in PowerShell, with the [environment and weights in place](#setup-on-windows), run this for the original machine.

```powershell
.\.venv\Scripts\python.exe experiments/001-inference-speed/run.py --hardware-id machine-01
```

On another laptop, omit `--hardware-id` for an unprofiled trial or use its own [profile ID](../../hardware/README.md). Use `--model 'D:\weights\SmolLM2-135M-Instruct-Q4_K_M.gguf'` if the file is elsewhere. No server or API key is needed.

The runner prints four new filenames. Open them under `.local/runs/001-inference-speed/` to see the prompt, reply, settings and measurements. Each run gets a unique ID and each set of four shares a comparison ID. Only copy reviewed records into [results](results/). The file names printed by the runner identify which four belong together.

## What we tested

**Hypothesis.** Keeping the model loaded will reduce the wait for the first visible text. We varied only whether the request was the first one since initialization. We timed loading separately.

> In two sentences, explain why a laptop needs both RAM and an SSD.

[run.py](run.py) follows the [local response timing v1 procedure](../../benchmarks/suites/local-response/README.md).

1. **Load once.** Python checks the [GGUF digest](../../models/smollm2/135m-instruct-q4-k-m/model.yaml) and asks llama.cpp to open the model in the same process. Four CPU threads do the work. The context holds up to 1,024 tokens, which is enough for this task.
2. **Ask four times.** The GGUF chat template adds system text and role markers to the [user message](../../benchmarks/datasets/ram-and-ssd/v1.json). The model processed 45 prompt tokens every time. Each request starts with a fresh conversation. We use temperature 0, seed 42 and a 96-token output limit.
3. **Measure and close.** Python measures the wait to the first visible text and to the end of the stream. llama.cpp measures the time spent computing successive tokens. The runner saves one JSON record per request and releases the model in a `finally` block.

## Observations

Model initialization took **165.057 ms**. Adding that to the first request gives about **313 ms** to first text and **970 ms** to the end of the answer. These times exclude Python startup and reading the file to verify its checksum.

| Record | First text (ms) | Full request (ms) | Decode tokens/s |
| --- | ---: | ---: | ---: |
| [First](results/89585d463264402ba5c498fc5fb88d10-01.json) | 148.312 | 804.989 | 91.26 |
| [Repeat 1](results/89585d463264402ba5c498fc5fb88d10-02.json) | 155.483 | 930.936 | 77.18 |
| [Repeat 2](results/89585d463264402ba5c498fc5fb88d10-03.json) | 127.197 | 745.296 | 96.83 |
| [Repeat 3](results/89585d463264402ba5c498fc5fb88d10-04.json) | 126.008 | 815.763 | 86.84 |
| **Median of three repeats** | **127.197** | **815.763** | **86.84** |

All four replies were identical and stopped normally. For example, [repeat 3](results/89585d463264402ba5c498fc5fb88d10-04.json) used 58 single-token evaluations in 667.896 ms. Dividing 58 by 0.667896 gives 86.84 decode tokens/s. The full request also includes prompt evaluation, sampling and streaming.

The model followed the two-sentence instruction. It overstated what an SSD can do by suggesting it prevents lag or freezing. A useful follow-up is to check whether the model explains that RAM holds active data while an SSD retains files after power is removed.

**Limits.** This is one prompt, one process and three warm repeats on a plugged-in laptop. Available system memory and background load can change between requests. File verification and a prior integration test may have warmed the operating system's file cache. The first measurement describes a newly opened model, with no guarantee of a cold disk. This trial does not estimate peak RAM or general answer quality.

## Setup on Windows

The tested environment used 64-bit Python 3.12.1 on Windows 11. [requirements.txt](requirements.txt) pins the CPU wheel for CPython 3.12 on Windows x64 and its dependencies. From the repository root, run the following once in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r experiments/001-inference-speed/requirements.txt

$weights = New-Item -ItemType Directory -Force -Path .local/weights
$file = 'SmolLM2-135M-Instruct-Q4_K_M.gguf'
$revision = '09816acd5d99df7be770d85ea30822623dab342c'
$url = "https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/resolve/$revision/$file"
$path = Join-Path $weights.FullName $file
if (-not (Test-Path -LiteralPath $path)) {
    Invoke-WebRequest -Uri $url -OutFile $path
}
Get-FileHash -Algorithm SHA256 -LiteralPath $path
```

Compare the hash with [model.yaml](../../models/smollm2/135m-instruct-q4-k-m/model.yaml). The runner also checks it automatically. [Run the tests](../../tests/README.md#inference-timing) or [repeat the trial](#try-it-again). A warning that the context is shorter than the model's training context is expected at this setting.

For these records, `git_head` is the base commit while the runner was under review. `runner_sha256` identifies the exact Python source with LF line endings. The dependency versions, model digest and prompt are pinned so the procedure can be repeated. Timing will vary.

[Experiments](../README.md) · [Model history](../../models/smollm2/135m-instruct-q4-k-m/README.md#experiment-history)
