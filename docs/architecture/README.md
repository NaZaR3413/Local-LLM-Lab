# Architecture

Explain how the lab's components fit together. Add diagrams, data flows and interface descriptions here as the software evolves. Distinguish implemented behavior from proposed designs.

## Initial design

[How we test a local model](model-testing.md) covers candidate selection, variant registration, controlled comparisons and the links between run records and model histories.

The initial folder layout follows a simple rule. An [experiment](../../experiments/README.md) owns its runs. A run identifies a [model variant](../../models/README.md) and a [hardware profile](../../hardware/README.md). The model page can then link to its runs across multiple experiments.

Document the reasons behind major changes in [decisions](../decisions/README.md).

[Documentation](../README.md)
