# Dataset recipes

One folder per dataset. A recipe turns published data into a dataset in the
[`genomic-benchmarks-data`](https://github.com/genomic-benchmarks/genomic-benchmarks-data)
format.

To add one, copy `_template/` to a folder named after the dataset and fill in:

| File | What it holds |
|---|---|
| `README.md` | The task card: biological question, source, input, label, splits, metric, known confounders |
| `dataset.json` | The hand-written part of the dataset's metadata entry. The field meanings are the `description`s in [`schemas/metadata.schema.json`](../schemas/metadata.schema.json) |
| `recipe.py` | Downloads the upstream data and returns one table per split, as [Building a dataset](#building-a-dataset) says |
| `split_hashes.json` | The `split_hash` of each split. The build step writes it on the first build; commit it (see [Pinned splits](#pinned-splits)) |

Candidates that have a task card but no recipe yet are in
[`_candidates/`](_candidates/).

`collection.json` holds the collection-level fields that every dataset here
shares.

A dataset is accepted once it passes the schema validator and has its
[`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc)
report attached.

- **Folder name**: the same as `dataset_name` in `dataset.json`.
- **Model-agnostic data**: no U/T conversion, truncation or tokenization. That
  is the model adapters' job.
- **License**: every recipe records its upstream license in `licence` in
  `dataset.json`. If the upstream license forbids redistribution, commit the
  recipe only, never data files.
- **`core_set`** in `dataset.json` is `false`. Which datasets are in the core
  set is decided in `genomic-benchmarks-data`, not here.
- **No `__init__.py` in this folder**: code runs from the repository root, and a
  `datasets` package here would shadow the Hugging Face `datasets` library.

## Building a dataset

The build step (`shared/build.py`, still to be written) turns a recipe into a
dataset. Run it from the repository root:

```bash
uv run python -m shared.build <dataset_name>
```

Don't run `recipe.py` itself: the build step loads it by its file path. Then it:

1. Calls `build(raw_dir)` in `recipe.py`, which returns one pandas DataFrame
   per split in `dataset.json`, for example
   `{"train": ..., "val": ..., "test": ...}`.
2. Checks the tables against `dataset.json`: the split names, and the columns
   that `seq_col` and `label_col` name.
3. Compares each split's `split_hash` with `split_hashes.json`, and stops if
   one differs (see [Pinned splits](#pinned-splits)). If the file isn't there,
   it writes it.
4. Adds the `id` and `row_index` columns in front, with gb-data's
   `sequence_ids`.
5. Writes each split to the data root (see [Where the data goes](#where-the-data-goes)):
   as gzipped CSV, or as Parquet if a column holds lists, which CSV would read
   back as strings.
6. Computes each split's `split_metadata` (checksums, lengths, labels) and
   combines it with `collection.json` and every `dataset.json` into the
   collection's metadata file. Nobody edits that file by hand.

A recipe:

- **Returns** the sequence and label columns under the names `dataset.json`
  gives them. Other columns, for example a gene ID, may stay. It doesn't add
  `id` or `row_index`.
- **Is deterministic**: the same downloads give the same rows in the same
  order. A random split uses a seed fixed in the recipe. `split_hashes.json`
  catches a build that differs.
- **Downloads only into `raw_dir`**, and keeps its intermediate files there.
  It uses a file that is already there instead of downloading it again.
- **Runs in the root environment**. Add a package it needs to the root
  `pyproject.toml` with `uv add <package>`.
- **May import from `shared`**.

### Pinned splits

A row's `id` is its row number
(`<collection>:<dataset>:<major_version>:<split>:<index>`). Everyone builds
the datasets on their own machine, so each build of a dataset must give the
same rows in the same order, or one `id` names different sequences on
different machines.

`split_hashes.json` holds the `split_hash` of each split from the build that
was reviewed: SHA-256 over the sequence columns, in row order. A build that
differs means that the upstream data or the recipe changed, and the build step
stops. The hash covers the sequences, not the labels.

To change the rows of a merged dataset on purpose, raise `major_version` in
`dataset.json`, delete `split_hashes.json` and build again.

## Where the data goes

Data never goes into git. It sits under one data root: `data/` in the
repository, which git ignores, or the folder that the environment variable
`HACKATHON_DATA` names.

| Path under the data root | What it holds |
|---|---|
| `raw/<dataset_name>/` | The recipe's downloads: its `raw_dir` |
| `<collection>/<dataset_name>_<split>.csv.gz` | The built splits (`.parquet` for a split with a list-valued column) |
| `<collection>/<collection>_metadata.json` | The collection's metadata, from the build step |
| `cache/` | Embeddings, as [`shared/README.md`](../shared/README.md#embedding-cache) says |

`<collection>` is `collection` in `collection.json`. The file names follow
gb-data's own layout.
