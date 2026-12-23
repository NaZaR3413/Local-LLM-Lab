# Local response timing v1

**Question.** How long does a person wait for a reply after opening a model and on subsequent requests?

Use the [RAM and SSD v1](../../datasets/ram-and-ssd/v1.json) user message and the model's embedded chat template. Start a fresh Python process. After verifying the file, time model initialization. Use CPU only, four threads for prompt processing and generation, a 1,024-token context, temperature zero, seed 42 and a 96-token output limit. There is no wall-clock timeout in this version.

Send one initial request and three repeats in the same process. Reset the conversation and performance counters before each request. Reprocess the full prompt each time. Close the model at the end.

- **First text** measures milliseconds from starting the chat request to the first streamed content containing a non-whitespace character. Stream events can contain zero or several tokens.
- **Total time** measures milliseconds from the same starting point until the stream ends. Both timers exclude model initialization, file verification and writing results.
- **Decode speed** uses llama.cpp's single-token evaluation count divided by its evaluation time in seconds. These counters exclude prompt processing and can differ from the number of tokens displayed. Return no rate when the count or duration is unavailable or zero.

Report the first attempt separately. Take the median of each metric over successful warm requests, and report the sample size. Keep the finish reason. Flag output stopped by the length limit. Keep timing for truncated replies and exclude failed attempts or missing metrics from the corresponding medians. An empty response is a failure. Stop on an exception and retain the failed attempt.

See [experiment 001](../../../experiments/001-inference-speed/README.md) for the runner and records.
