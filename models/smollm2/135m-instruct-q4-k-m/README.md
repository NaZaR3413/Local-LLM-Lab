# SmolLM2 135M Instruct · Q4_K_M

This is the lab's first CPU trial. [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) is the original model. [Bartowski's GGUF conversion](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/tree/09816acd5d99df7be770d85ea30822623dab342c) packages the tokenizer, chat template and quantized weights in one file.

[model.yaml](model.yaml) pins the source revision, filename, size and SHA-256. Follow the [Windows setup](../../../experiments/001-inference-speed/README.md#setup-on-windows) to download that file into `.local/weights/`. The runner verifies its digest before loading. Only the reference belongs in Git.

## Experiment history

<!-- AUTO-GENERATED:START -->

- [001 · Inference speed](../../../experiments/001-inference-speed/README.md) on [machine-01](../../../hardware/machine-01.yaml) — [first](../../../experiments/001-inference-speed/results/89585d463264402ba5c498fc5fb88d10-01.json), [repeat 1](../../../experiments/001-inference-speed/results/89585d463264402ba5c498fc5fb88d10-02.json), [repeat 2](../../../experiments/001-inference-speed/results/89585d463264402ba5c498fc5fb88d10-03.json), [repeat 3](../../../experiments/001-inference-speed/results/89585d463264402ba5c498fc5fb88d10-04.json)

<!-- AUTO-GENERATED:END -->

[SmolLM2 family](../README.md) · [Catalog](../../README.md)
