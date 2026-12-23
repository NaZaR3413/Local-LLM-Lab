# Software changes v1

Can a model distinguish a new capability (`feat`) from a correction to existing behavior (`fix`)? These ten English descriptions were written for the lab and are available under the [repository license](../../../LICENSE).

- [cases.json](v1/cases.json) holds the stable ID and description for each change. Only the description goes into the prompt.
- [answers.json](v1/answers.json) maps each ID to its expected label. The evaluator joins replies to this key by ID after generation.

Each topic supplies one example of each class. The order mixes topics and classes. None of the descriptions contains the words “feature”, “bug”, “feat” or “fix”.

| Topic | New capability | Correction |
| --- | --- | --- |
| Calendar | 01 · Recurrence rule | 10 · Duplicate event |
| File search | 06 · Size filter | 02 · Missing matches |
| Checkout | 08 · Split payment | 03 · Double charge |
| Reading | 04 · Private notes | 07 · Lost position |
| Timers | 09 · Per-preset sounds | 05 · Unexpected restart |

The numbers above refer to IDs such as `change-01`. A constant prediction earns 5/10. One answer changes accuracy by ten percentage points. The set is small, synthetic and limited to one type of change at a time. It cannot establish performance on real commits or other tasks.

Keep v1 unchanged for comparisons. Create another version if any description, order or label changes. Use separate examples when designing prompts and reserve unseen cases before evaluating a trained adapter.

[Classification suite](../../suites/change-classification/README.md) · [Datasets](../README.md)
