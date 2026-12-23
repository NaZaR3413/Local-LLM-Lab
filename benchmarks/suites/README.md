# Benchmark suites

A suite describes how to run and score a repeatable task. Add one folder per suite when it has a concrete use, such as measuring inference speed or classifying code changes.

Document the suite ID and version, [dataset](../datasets/README.md), prompt format, settings, warm-up policy, repetitions, timeout, scoring rules and units. Explain how failed requests and malformed answers affect the score.

Keep the measurement procedure here and the question being investigated in the [experiment](../../experiments/README.md). When a scoring change affects comparability, give it a new version.

- [Local response timing v1](local-response/README.md) measures time to first text, total request time and decode speed.
- [Software change classification v1](change-classification/README.md) scores exact labels and counts malformed replies and failed requests.

[Benchmarks](../README.md)
