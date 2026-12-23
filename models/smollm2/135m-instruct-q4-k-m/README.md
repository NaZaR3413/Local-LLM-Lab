# SmolLM2 135M Instruct · Q4_K_M

This is the lab's first CPU trial. [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) is the original model. [Bartowski's GGUF conversion](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/tree/09816acd5d99df7be770d85ea30822623dab342c) packages the tokenizer, chat template and quantized weights in one file.

[model.yaml](model.yaml) pins the source revision, filename, size and SHA-256. Follow the [Windows setup](../../../experiments/001-inference-speed/README.md#setup-on-windows) to download that file into `.local/weights/`. The runner verifies its digest before loading. Only the reference belongs in Git.

## Experiment history

<!-- AUTO-GENERATED:START -->

- [001 · Inference speed](../../../experiments/001-inference-speed/README.md) on [machine-01](../../../hardware/machine-01.yaml) — [first](../../../experiments/001-inference-speed/results/89585d463264402ba5c498fc5fb88d10-01.json), [repeat 1](../../../experiments/001-inference-speed/results/89585d463264402ba5c498fc5fb88d10-02.json), [repeat 2](../../../experiments/001-inference-speed/results/89585d463264402ba5c498fc5fb88d10-03.json), [repeat 3](../../../experiments/001-inference-speed/results/89585d463264402ba5c498fc5fb88d10-04.json)

- [002 · Task accuracy](../../../experiments/002-task-accuracy/README.md) on [machine-01](../../../hardware/machine-01.yaml) — [01](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-01.json), [02](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-02.json), [03](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-03.json), [04](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-04.json), [05](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-05.json), [06](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-06.json), [07](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-07.json), [08](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-08.json), [09](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-09.json), [10](../../../experiments/002-task-accuracy/results/924449bdc43e467e98aaa94c56e7c35b/924449bdc43e467e98aaa94c56e7c35b-change-10.json)

<!-- AUTO-GENERATED:END -->

[SmolLM2 family](../README.md) · [Catalog](../../README.md)
