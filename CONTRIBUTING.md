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

## Licensing of contributions

By submitting a contribution to this repository, you agree that it is licensed
under the [Apache License, Version 2.0](LICENSE), as described in Section 5 of
the license ("Submission of Contributions"), unless you explicitly state
otherwise.

What a thing *is* decides its license:

| Contribution | License |
|---|---|
| Code, documentation, configuration | Apache-2.0 |
| Datasets, metadata, results, reports | CC-BY 4.0 |

- **Datasets**: `metadata.yaml` carries both `license` (ours, CC-BY 4.0) and
  `source_license` (the original dataset's). Sequences remain under their source
  license. A dataset whose source license forbids redistribution is contributed
  as a recipe only, without the data files.
- **Model adapters**: the adapter README states the license of the original
  model weights (some are non-commercial). Do not commit weights.
- **Third-party code**: do not copy code from AGPL-licensed projects (for
  example mRNABench or MultiMolecule). Code under another permissive license
  keeps its original copyright header, and is listed in `NOTICE`.
