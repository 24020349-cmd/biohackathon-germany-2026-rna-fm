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

## Embedding cache

The embedding runner writes the cache, and the diagnostics read only the cache.
One entry is one adapter run: one split, one sequence column, one model, one
variant and one level. Each entry is a folder under the data root (see
[`datasets/README.md`](../datasets/README.md#where-the-data-goes)):

```
cache/<model>/<variant>/<level>/<collection>/<dataset>/<major_version>/<split>/<seq_col>/
    embeddings.npz   the adapter's output, as the contract in models/README.md gives it
    run.json         the runner's record of the run
```

The model comes first, so that one model's embeddings can be copied or deleted
as one folder, for example the ones precomputed for a large model.

`run.json` holds:

- the eight parts of the path
- `split_hash`: the split's, computed with [`split_hash.py`](split_hash.py)
  from the split that `load_dataset` returns
- `adapter_hash`: SHA-256 over the adapter's `adapter.py`, `pyproject.toml` and
  `uv.lock`. The adapter pins its weights in `adapter.py`, so new weights
  change it too
- the repository commit, and whether the working tree had uncommitted changes
- the device, and when the run started and ended

There is no central manifest, because parallel runs would write to it at the
same time. To list the cache, find its `run.json` files.

- **Stale entries**: an entry is stale when its `split_hash` or `adapter_hash`
  differs from the current one. Diagnostics refuse a stale entry. The runner
  skips an entry that is up to date, and runs a stale one again.
- **Complete entries only**: the runner writes into a temporary folder and
  renames it when the run is done, so a run that crashes never looks complete.
- **Uncommitted changes** are recorded, not refused. The diagnostic report
  marks the results that come from them.
- **No labels**: the cache holds only `id` and the embeddings. Diagnostics get
  the labels from `load_dataset` and join them on `id`.
- **Levels**: `sequence` by default, and `nucleotide` only for a dataset with
  nucleotide-level labels. Those embeddings are large: about 90 GB for one
  model on RiboNN's human transcripts.
