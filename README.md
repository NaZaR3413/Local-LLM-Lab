# Local LLM Lab

Local LLM Lab is a place to find out which language models work well on everyday hardware. Each experiment asks a question, describes how to test it, and keeps the evidence alongside the method.

**First trial** — [Run SmolLM2 on a laptop CPU](experiments/001-inference-speed/README.md) and inspect four recorded replies. Python loads a local GGUF file through `llama-cpp-python`. Once the dependencies and weights are on disk, inference works offline.

## Start here

- **Understand the design.** Read [How we test a local model](docs/architecture/model-testing.md) for the candidate models, first comparisons and recording workflow.
- **Follow the [experiment roadmap](experiments/README.md#experiment-roadmap).** Next, test whether SmolLM2 can [classify software changes](experiments/002-task-accuracy/README.md). Compare prompts before deciding which models merit fine-tuning.
- **Add a model.** Follow the [catalog instructions](models/README.md) when testing a new variant.

## Where things belong

| Folder | What belongs here |
| --- | --- |
| [experiments](experiments/README.md) | Research questions, procedures, findings and the original records of each run |
| [models](models/README.md) | Model identities, exact variants, source references and experiment histories |
| [benchmarks](benchmarks/README.md) | Reusable tasks, datasets and scoring rules |
| [hardware](hardware/README.md) | Reproducible descriptions of the machines used in runs |
| [docs](docs/README.md) | Concepts, guides, architecture and design decisions |
| [src](src/README.md) | Reusable Python code for the lab |
| [scripts](scripts/README.md) | Maintenance tools, including the planned index generator |
| [tests](tests/README.md) | Automated checks for the lab's own software |

## How the records fit together

A run connects one model variant, one hardware profile and one experiment. Store each run once in the experiment's `results/` folder. Link to those records from the model's history so readers can browse the same evidence from either direction.

Keep model weights, private prompts, credentials and unreviewed logs outside this public repository. Review data before publishing it.

## License

Project code is covered by the [MIT license](LICENSE). Check the terms for each third-party model and dataset separately.
