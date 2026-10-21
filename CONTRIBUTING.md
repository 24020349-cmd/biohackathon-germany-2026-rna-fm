# Contributing

This is the working repository for the BioHackathon Germany 2026 project
*Benchmarking and interpreting RNA foundation models*.

## Where contributions go

- **Dataset recipes, model adapters and diagnostics**: pull requests to this repository.
- **New QC checks**: pull requests to
  [`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc),
  not here. Its
  [contributing guide](https://github.com/genomic-benchmarks/genomic-benchmarks-qc/blob/main/CONTRIBUTING.md)
  says how to set up, test and open the pull request.

## How a contribution goes

1. Pick an [issue](https://github.com/genomic-benchmarks/biohackathon-germany-2026-rna-fm/issues)
   and comment on it, so that nobody else starts the same work. For something
   that has no issue yet, open one first.
2. Work on a branch, or on a fork if you don't have write access.
3. Open a pull request that names the issue (`Closes #12`), and fill in the
   checklist in its description.
4. The work package lead reviews it. For a dataset, the reviewer also builds
   it on their own machine, from a fresh download, and the build must agree
   with the pull request's `split_hashes.json`. A pull request is merged once
   the checks pass and one reviewer approves.

## Setting up

You need git and [uv](https://docs.astral.sh/uv/getting-started/installation/).
Clone the repository, and run the smoke test from its root to check the setup:

```bash
git clone https://github.com/genomic-benchmarks/biohackathon-germany-2026-rna-fm.git
cd biohackathon-germany-2026-rna-fm
uv run python -m shared.smoke_test
```

On the first run, uv installs the environment. The test ends with
`smoke test passed`. Each model adapter has its own environment, which uv
installs the first time the adapter runs.

- For a dataset, you also need `genomic-benchmarks-qc` and MMseqs2 for the QC
  report (step 4 of [Adding a dataset](#adding-a-dataset)).
- On a shared machine, such as the login node of a cluster, set
  `OMP_NUM_THREADS=1`. Otherwise numpy and scikit-learn start one thread per
  core, and they run much more slowly.

## Adding a dataset

1. If the dataset has a task card in [`datasets/_candidates/`](datasets/_candidates/),
   start from it, and settle its `TODO`s.
2. Copy [`datasets/_template/`](datasets/_template/) to
   `datasets/<dataset_name>/`, and fill in the four files as
   [`datasets/README.md`](datasets/README.md) says. The task card becomes the
   folder's `README.md`. Delete it from `_candidates/`.
3. Build it from the repository root with
   `uv run python -m shared.build <dataset_name>`, as
   [Building a dataset](datasets/README.md#building-a-dataset) says. It writes
   one file per split under `data/`.
4. Run [`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc#quick-start)
   on the files: `gb-qc evaluate-classes` on all splits (add `--regression`
   for a continuous label) and `gb-qc evaluate-splits` on train against test.
   `evaluate-splits` also needs MMseqs2, which gb-qc doesn't install: see its
   [installation notes](https://github.com/genomic-benchmarks/genomic-benchmarks-qc#installation).
   Zip the output folder and attach it to the pull request.
5. Commit the recipe folder only, with the `split_hashes.json` that the build
   step wrote. The data files stay on your machine: the recipe rebuilds them.

## Adding a model adapter

1. Copy [`models/_template/`](models/_template/) to `models/<name>/`, in
   lowercase with underscores, and fill in its files as
   [`models/README.md`](models/README.md) says. The adapter must follow the
   contract there.
2. Run the adapter by hand on a few sequences, as
   ["Running an adapter by hand"](models/README.md#running-an-adapter-by-hand)
   shows, at each level the model supports. Check that `embeddings.npz` has
   the arrays and shapes that the contract gives.
3. Commit the adapter folder only, without weights.

## Checks on pull requests

Every pull request runs [`shared/check_structure.py`](shared/check_structure.py).
It can't build a dataset or run a model, so it checks what it can without them:

- Each dataset and model folder has the files of its `_template/`, its README
  fills in every section of the template's README, and no `<placeholder>` is
  left.
- `dataset.json` passes the schema, apart from `split_metadata`, which the
  build step computes.
- A recipe defines `build(raw_dir)`, and `split_hashes.json` has a
  `split_hash` for each split.
- `source.json` and `model.yaml` pass their schemas in [`schemas/`](schemas/),
  and an adapter's README describes each variant that `model.yaml` lists.
- An adapter imports nothing from this repository and reads `ADAPTER_INPUT` and
  `ADAPTER_OUT`.
- No data files, weights or files larger than 1 MB are committed.

Run it from the repository root before you open the pull request:

```bash
uv run python -m shared.check_structure
```

Every pull request also runs the smoke test,
[`shared/smoke_test.py`](shared/smoke_test.py). It builds the synthetic
dataset `planted_gc`, embeds it with the k-mer control and probes its label, so
it tests the shared code, not your dataset or adapter. If you change `shared/`,
run it too (about 30 seconds):

```bash
uv run python -m shared.smoke_test
```

The checklist in the pull request template covers what the checks can't see:
that the recipe or adapter runs, the gb-qc report, and the license evidence.

## Licensing of contributions

By submitting a contribution to this repository, you agree that it is licensed
under the [Apache License, Version 2.0](LICENSE), as described in Section 5 of
the license ("Submission of Contributions"), unless you explicitly state
otherwise.

What a thing *is* decides its license:

| Contribution | License |
|---|---|
| Code, documentation, configuration | Apache-2.0 |
| Datasets and metadata | CC-BY 4.0 where the upstream license allows; otherwise upstream's terms |
| Results, reports | CC-BY 4.0 |

- **Datasets**: each recipe records the license of its upstream data, and the
  dataset's license follows from it: CC-BY 4.0 where upstream allows, otherwise
  upstream's terms (for example NC or SA conditions carry over). A dataset whose
  upstream license forbids redistribution is contributed as a recipe only,
  without the data files. If a dataset is later added to `genomic-benchmarks-data`,
  its license goes into the collection's `licence` block.
- **Model adapters**: the adapter README states the license of the original
  model weights (some are non-commercial). Do not commit weights.
- **Third-party code**: do not copy code from AGPL-licensed projects (for
  example mRNABench or MultiMolecule). Code under another permissive license
  keeps its original copyright header, and is listed in `NOTICE`.
