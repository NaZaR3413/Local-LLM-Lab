# Maintenance scripts

Keep developer utilities for maintaining the repository here. Examples include checking record references and rebuilding Markdown indexes. Reusable application logic belongs in [src](../src/README.md).

## Planned model history generator

A future `generate_indexes.py` should read the [model catalog](../models/README.md) and the run records under [experiments](../experiments/README.md).

1. Match each record to a model variant using its stable model ID. Report missing IDs, unknown references and duplicate run IDs.
2. Group runs for that variant by experiment. Include a relative link to the experiment and links to its matching run records.
3. Replace only the text between the history markers on the variant README. Preserve handwritten notes.
4. Sort entries consistently so rerunning the generator on unchanged records produces no changes.

The experiment records are authoritative. A generated history can always be rebuilt from them.
