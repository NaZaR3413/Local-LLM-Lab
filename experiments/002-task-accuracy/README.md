# 002 · Can a local model distinguish a feature from a bug fix?

**Planned.** Start with [SmolLM2 135M Instruct Q4_K_M](../../models/smollm2/135m-instruct-q4-k-m/README.md) on [machine-01](../../hardware/machine-01.yaml). No scored runs have been recorded.

**Hypothesis.** With instructions alone, the model will correctly label more than five of ten balanced cases. Always guessing the same label scores 5/10. This small trial helps identify errors worth investigating.

## First comparison

1. Prepare ten short synthetic software changes, five new features and five bug fixes. Use stable case IDs and keep the answer key separate. Avoid giving away the answer with words like “feature” or “fix”. Save the versioned cases under [datasets](../../benchmarks/datasets/README.md).
2. Define a [benchmark suite](../../benchmarks/suites/README.md) with the prompt and scoring rules below. Give each case a fresh conversation. Use the same local chat interface, CPU settings, 1,024-token context, temperature zero and seed 42 as [001](../001-inference-speed/README.md). Limit each reply to 16 new tokens.
3. Send the ten cases once each with the same instruction and no worked examples. Save the raw reply, finish reason, latency and case ID with the [common run fields](../README.md#what-a-run-should-capture). Use a shared comparison ID.
4. Score the replies before revising the prompt. Reuse the same cases and settings for future models so only the model variant changes.

## Proposed user message

```text
Classify the software change. Use feat for a new capability and fix for a correction to existing behavior.
Reply with exactly one label, feat or fix.

Change: {description}
```

## Score and decide what to try next

Trim surrounding whitespace and lowercase each reply. A single `feat` or `fix` is valid. A valid label earns one point only when it matches the answer key. Explanations, empty replies and other labels are invalid. Report failed requests separately. Invalid replies and failures earn zero and stay in the denominator.

Report correct answers out of ten, correct answers per class out of five, invalid replies and failures. Inspect whether errors came from choosing the wrong label or ignoring the requested format. In 003, test whether adding two examples from outside these ten cases changes those errors.

These cases become development examples once we use the results to choose a prompt. Reserve fresh cases for evaluating any future adapter.

[Experiment roadmap](../README.md#experiment-roadmap) · [Testing design](../../docs/architecture/model-testing.md#task-accuracy-and-prompt-engineering)
