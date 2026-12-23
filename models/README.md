# Model catalog

This catalog groups models by family and variant. Each variant page links to the experiments that used it, including repeat runs on different machines.

- [SmolLM2](smollm2/README.md) · [135M Instruct Q4_K_M](smollm2/135m-instruct-q4-k-m/README.md)

Keep suggested models in the [testing design](../docs/architecture/model-testing.md#1-choose-a-candidate) until testing begins.

## Adding a model

1. Reuse the family folder or create a new one with a short overview.
2. Create a variant folder for a distinct size, tuning or quantization. Use the full quantization name when two variants would otherwise share a folder name.
3. Describe the variant in its README. Add a `model.yaml` with a stable model ID, provider, exact revision and filename or tag, source URL, license reference and quantization.
4. Link the family from this catalog and the variant from its family page. Add an [experiment history section](../docs/architecture/model-testing.md#4-save-the-evidence-and-update-the-history) to the variant page.
5. Record the downloaded artifact's digest with each [run](../experiments/README.md). If a provider updates a tag, earlier runs will still identify the version they used.

Model weights stay in the local runtime's storage. Keep history links between the markers on each variant page so the [planned index generator](../scripts/README.md) can update them later.
