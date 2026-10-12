# Contributing

This is the working repository for the BioHackathon Germany 2026 project
*Benchmarking and interpreting RNA foundation models*.

How to add a dataset, a model adapter or a QC check, how to run the validator,
and the pull-request checklist will be added here before the hackathon.

## Where contributions go

- **Dataset recipes, model adapters and diagnostics**: pull requests to this repository.
- **New QC checks**: pull requests to
  [`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc),
  not here.

## Checks on pull requests

Every pull request runs [`shared/check_structure.py`](shared/check_structure.py).
It can't build a dataset or run a model, so it checks what it can without them:

- Each dataset and model folder has the files of its `_template/`, its README
  fills in every section of the template's README, and no `<placeholder>` is
  left.
- `dataset.json` passes the schema, apart from `split_metadata`, which the
  build step computes.
- An adapter imports nothing from this repository and reads `ADAPTER_INPUT` and
  `ADAPTER_OUT`.
- No data files, weights or files larger than 1 MB are committed.

Run it from the repository root before you open the pull request:

```bash
uv run python -m shared.check_structure
```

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
