# Benchmarks

A benchmark defines a measurement that multiple [experiments](../experiments/README.md) can reuse. Keep the inputs and the rules for interpreting outputs here.

| Folder | What to add |
| --- | --- |
| [datasets](datasets/README.md) | Versioned prompts, cases, expected answers and data provenance |
| [suites](suites/README.md) | Procedures that select cases, control the run and calculate metrics |

For example, an inference speed suite could measure the same prompts while one experiment varies model size and another varies context length. Each experiment keeps its own run records in its `results/` folder. The suite stays reusable.
