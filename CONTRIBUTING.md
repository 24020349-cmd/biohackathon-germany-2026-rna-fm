# Contributing

This is the working repository for the BioHackathon Germany 2026 project
*Benchmarking and interpreting RNA foundation models*.

## Where contributions go

| Work package | Contribution | Where | How |
|---|---|---|---|
| WP1a | A dataset recipe | This repository | [Adding a dataset](#adding-a-dataset) |
| WP1b | A QC check | [`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc), not here | Its [contributing guide](https://github.com/genomic-benchmarks/genomic-benchmarks-qc/blob/main/CONTRIBUTING.md) |
| WP2 | A model adapter | This repository | [Adding a model adapter](#adding-a-model-adapter) |
| WP3 | A diagnostic | This repository | The rules in [`diagnostics/README.md`](diagnostics/README.md) |

## How a contribution goes

1. Pick an [issue](https://github.com/genomic-benchmarks/biohackathon-germany-2026-rna-fm/issues)
   and comment on it, so that nobody else starts the same work. For something
   that has no issue yet, open one first.
2. Work on a branch, or on a fork if you don't have write access. Don't push
   to `main`: every change goes in through a pull request.
3. Open a pull request that names the issue (`Closes #12`), and fill in the
   checklist in its description.
4. The work package lead reviews it, for a dataset as
   [Reviewing a dataset](#reviewing-a-dataset) says. A pull request is merged
   once the checks pass and one reviewer approves.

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

On a shared machine, such as the login node of a cluster, set
`OMP_NUM_THREADS=1`. Otherwise numpy and scikit-learn start one thread per
core, and they run much more slowly.

## Adding a dataset

A dataset is a recipe: a folder `datasets/<dataset_name>/` that turns the
upstream files into splits. Only the recipe goes into git. Everyone builds the
data on their own machine, and each build must give the same rows.
[`datasets/README.md`](datasets/README.md) has the rules, and the steps below
link to them.

### Before your first dataset: the QC tools

The pull request of a dataset carries a gb-qc report (step 7), so you also
need `gb-qc` and MMseqs2. Install them, and check them on `planted_gc` before
you start on your own dataset. Then a problem in step 7 comes from your
dataset, not from the tools.

1. Install [`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc)
   as a uv tool, which gets an environment of its own:

   ```bash
   uv tool install genomic-benchmarks-qc
   gb-qc --help
   ```

   The help lists two commands, `evaluate-classes` and `evaluate-splits`. If
   the shell doesn't find `gb-qc`, run `uv tool update-shell` and open a new
   shell.

2. Install MMseqs2, which `gb-qc evaluate-splits` uses to search for test
   sequences in train. It isn't a Python package, so uv can't install it. Use
   the precompiled build from MMseqs2, not the conda build: on more than one
   thread, the conda builds give incorrect alignments
   ([gb-qc's note](https://genomic-benchmarks.github.io/genomic-benchmarks-qc/guide/leakage/#backwards-alignments-on-conda-installed-mmseqs2)).
   On Linux, in a folder outside the repository, for example `~/tools`:

   ```bash
   curl -LO https://mmseqs.com/latest/mmseqs-linux-avx2.tar.gz
   tar xzf mmseqs-linux-avx2.tar.gz
   export PATH="$(pwd)/mmseqs/bin:$PATH"
   mmseqs version
   ```

   The `export` stays only until the shell closes. To keep it, add it to
   `~/.bashrc`, with the full path in place of `$(pwd)`. On a Mac, use
   `mmseqs-osx-universal.tar.gz`. On a Linux CPU without AVX2, use
   `mmseqs-linux-sse41.tar.gz`. The other builds are in the MMseqs2
   [installation guide](https://github.com/soedinglab/MMseqs2/wiki#installation).

3. Build `planted_gc`, the synthetic test dataset, and run the two QC commands
   on it from the repository root:

   ```bash
   uv run python -m shared.build planted_gc
   gb-qc evaluate-classes \
     --input data/*/planted_gc_train.csv.gz \
     --input data/*/planted_gc_val.csv.gz \
     --input data/*/planted_gc_test.csv.gz \
     --out-folder data/qc/planted_gc
   gb-qc evaluate-splits \
     --train-input data/*/planted_gc_train.csv.gz \
     --test-input data/*/planted_gc_test.csv.gz \
     --out-folder data/qc/planted_gc
   ```

   `data/*/` is the collection's folder, where the build step writes the splits
   ([Where the data goes](datasets/README.md#where-the-data-goes)). If you set
   `HACKATHON_DATA`, use that folder in place of `data/`. Open
   `data/qc/planted_gc/class/sequence/0_vs_1/gb-qc-report.html`. It must flag
   `Per sequence GC content` as Fail, with an AU-ROC of about 0.85: this is the
   shortcut that the dataset plants. The leakage report is in
   `data/qc/planted_gc/split/`.

### Steps

1. **Start from the task card.** If the dataset has a card in
   [`datasets/_candidates/`](datasets/_candidates/), start from it, and settle
   the `TODO`s in the parts that you build. A `TODO` that waits on someone
   else, such as an answer from the authors about the license, goes into the
   issue as a comment, not into the recipe.

2. **Make the folder.** Copy [`datasets/_template/`](datasets/_template/) to
   `datasets/<dataset_name>/`, in lowercase with underscores. Move the task card
   in as its `README.md`:
   - Keep the template's sections. Delete what only the card has: the `Status`
     line and the `Task type` and `Triage notes` sections, which served to
     choose the dataset. The task type goes into `dataset.json`.
   - Add the template's `This dataset:` line to the License section, with the
     dataset's license (see [Licensing of contributions](#licensing-of-contributions)).
   - Delete the card from `_candidates/`. If the card describes more than one
     dataset, or you build only a part of it, move only that part, and keep the
     rest of the card in `_candidates/`.

3. **Fill in `dataset.json`.** The field meanings are the `description`s in
   [`schemas/metadata.schema.json`](schemas/metadata.schema.json).
   - `dataset_name`: the folder name.
   - `task_type`: one of the values that the schema lists.
   - `label_categories`: for classification, it names each class code (the
     recipe codes the classes as integers, such as 0 and 1). For regression,
     it is `null`.
   - `splits`: the splits that the recipe returns. A validation split is
     optional: without one, the probe uses cross-validation on train
     ([`diagnostics/PROBE.md`](diagnostics/PROBE.md)).
   - `licence`: the upstream license, where you read it, and the evidence in
     `note`. While the issue waits for an answer about the license,
     `redistribution` is `unknown`.

4. **Pin the downloads in `source.json`**, with one entry for each file that
   the recipe reads ([Pinned downloads](datasets/README.md#pinned-downloads)).
   To get a file's SHA-256, download it into `data/raw/<dataset_name>/` and run
   `sha256sum <file>` (on a Mac, `shasum -a 256 <file>`). The build step uses a
   file that is already there, after it checks it. If the build step can't
   download a file, for example because the server needs a login, say in
   `note` how to get it by hand.

5. **Write `recipe.py`.** Its `build(raw_dir)` returns one pandas DataFrame
   per split. The docstring in the template and
   [Building a dataset](datasets/README.md#building-a-dataset) give the rules:
   the same downloads give the same rows, the sequences stay as upstream gives
   them (no U/T conversion, no truncation), and the recipe downloads nothing
   itself. If it needs a package, add it with `uv add <package>`.

6. **Build it, and run the structure check**, from the repository root:

   ```bash
   uv run python -m shared.build <dataset_name>
   uv run python -m shared.check_structure
   ```

   The build step writes one file per split under `data/`, and on the first
   build it writes `split_hashes.json`. If the rows aren't right, fix the
   recipe, delete `split_hashes.json` and build again
   ([Pinned splits](datasets/README.md#pinned-splits)). When the build step or
   the check stops, its message says why.

7. **Run gb-qc** on the splits:

   ```bash
   gb-qc evaluate-classes \
     --input data/*/<dataset_name>_train.csv.gz \
     --input data/*/<dataset_name>_test.csv.gz \
     --out-folder data/qc/<dataset_name>
   gb-qc evaluate-splits \
     --train-input data/*/<dataset_name>_train.csv.gz \
     --test-input data/*/<dataset_name>_test.csv.gz \
     --out-folder data/qc/<dataset_name>
   ```

   - `evaluate-classes` takes every split: add an `--input` for each other
     split, such as `val`.
   - For a continuous label, add `--regression` to `evaluate-classes`.
   - If `dataset.json` gives the columns names other than `sequence` and
     `label`, add `--sequence-column` to both commands and `--label-column` to
     `evaluate-classes`.

   Open each `gb-qc-report.html` under `data/qc/<dataset_name>/`. Add each
   check that the report flags as Fail to "Known confounders" in the README,
   with what it means for the dataset. Then zip `data/qc/<dataset_name>/`.

8. **Commit, and open the pull request.** Commit:
   - the recipe folder, with the `split_hashes.json` that the build step wrote;
   - the card that you deleted or shortened in `_candidates/`;
   - `pyproject.toml` and `uv.lock`, if you added a package.

   Don't commit data files: they stay on your machine, and the recipe rebuilds
   them. Attach the zip of the gb-qc report to the pull request.

### Reviewing a dataset

For the reviewer. Every machine must build the same rows, so the reviewer
builds the dataset again:

1. Check out the pull request's branch. Delete `data/raw/<dataset_name>/`, and
   build the dataset from a fresh download. For a file that `note` in
   `source.json` says to get by hand, follow the note. The build must pass:
   then its rows agree with the pull request's `split_hashes.json`.
2. Read the gb-qc report. A Fail doesn't block the merge: a dataset is accepted
   once it passes the checks and has its report. Check that each Fail is in
   "Known confounders".
3. Check the license: the evidence in `note` in `dataset.json`, and that the
   `This dataset:` line follows from it.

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
