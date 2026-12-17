# Software tests

Use this folder to verify that the lab's own software behaves as expected. The [benchmark suites](../benchmarks/suites/README.md) measure model performance.

Start with small, deterministic checks that can run without an installed model. Useful cases include converting durations to tokens per second, handling an unavailable runtime and matching a run to the correct model.

Keep synthetic responses and small fixtures alongside the tests that use them. Separate checks that require a running model or second machine and document their prerequisites when added.

[Project overview](../README.md)
