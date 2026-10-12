# Shared code

Code that more than one part of the repository uses: the structure check that
CI runs on every pull request (`check_structure.py`), the metadata validator,
the dataset build step, the embedding runner, the embedding cache and the probe
runner.

The build step runs a recipe, as
[`datasets/README.md`](../datasets/README.md#building-a-dataset) says. The
embedding runner starts each model adapter in the adapter's own environment,
through the contract in [`models/README.md`](../models/README.md). Adapters
import nothing from here, so none of this code has to fit into a model's
environment. The probe runner follows
[`diagnostics/PROBE.md`](../diagnostics/PROBE.md).

This is not an installable package. Run code from the repository root, for
example `uv run python -m diagnostics.<name>`, so that `shared` is importable.
