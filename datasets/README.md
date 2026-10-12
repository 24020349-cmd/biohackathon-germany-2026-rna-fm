# Dataset recipes

One folder per dataset. A recipe turns published data into a dataset in the
[`genomic-benchmarks-data`](https://github.com/genomic-benchmarks/genomic-benchmarks-data)
format.

To add one, copy `_template/` to a folder named after the dataset and fill in:

| File | What it holds |
|---|---|
| `README.md` | The task card: biological question, source, input, label, splits, metric, known confounders |
| `dataset.json` | The hand-written part of the dataset's metadata entry. The field meanings are the `description`s in [`schemas/metadata.schema.json`](../schemas/metadata.schema.json) |
| `recipe.py` | Downloads the upstream data and writes one file per split |

Candidates that have a task card but no recipe yet are in
[`_candidates/`](_candidates/).

`collection.json` holds the collection-level fields that every dataset here
shares. A build step, still to be written, combines it with each `dataset.json`
and with what it computes from the built files (checksums, `split_hash`,
lengths, labels) into one collection metadata file. Nobody edits that file by
hand.

A dataset is accepted once it passes the schema validator and has its
[`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc)
report attached.

- **Folder name**: the same as `dataset_name` in `dataset.json`.
- **Model-agnostic data**: no U/T conversion, truncation or tokenization. That
  is the model adapters' job.
- **License**: every recipe records its upstream license in `licence` in
  `dataset.json`. If the upstream license forbids redistribution, commit the
  recipe only, never data files.
- **No `__init__.py` in this folder**: code runs from the repository root, and a
  `datasets` package here would shadow the Hugging Face `datasets` library.
