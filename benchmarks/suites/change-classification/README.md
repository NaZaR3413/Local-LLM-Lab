# Software change classification v1

Use [software changes v1](../../datasets/software-changes/README.md) in its fixed order. Insert only the description into the [user message](prompt-v1.txt). The model sees the two allowed labels in the instruction and no worked examples. Case IDs and expected answers stay outside the chat.

## Procedure

Load the model once with a 1,024-token context, four CPU threads for prompt processing and decoding, and no GPU layers. Reset the conversation before each request. Use the model's chat template, temperature 0, seed 42, streaming and a limit of 16 new tokens. There is no extra stop string, warm-up, retry or wall-clock timeout. Each of the ten cases gets one attempt.

Preserve the raw text and finish reason. Measure elapsed milliseconds from the chat call through the last stream event. A length limit remains visible in the record. Grade the text actually returned.

## Scoring

Check the request status first. For completed requests, trim surrounding whitespace and lowercase the entire reply. Do not extract a label from a longer answer.

| Outcome | Example when the expected answer is `feat` | Points |
| --- | --- | ---: |
| Correct | ` FEAT ` | 1 |
| Wrong label | `fix` | 0 |
| Invalid format | `feat.`, a sentence, both labels or an empty reply | 0 |
| Failed request | The runtime raises an exception | 0 |

**Accuracy = correct answers / 10.** Report correct answers for each class out of five and count each outcome separately. A missing or duplicate case makes a batch incomplete. Never score a partial batch using a smaller denominator. The evaluator also checks the comparison ID and dataset digest before scoring stored records.

[Experiment 002](../../../experiments/002-task-accuracy/README.md) · [Suites](../README.md)
