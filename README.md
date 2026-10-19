# Benchmarking and interpreting RNA foundation models

A project at the [5th BioHackathon Germany](https://www.denbi.de/de-nbi-events/2051-5th-biohackathon-germany)
(de.NBI / ELIXIR-DE, 7–11 December 2026, Göttingen).

RNA foundation models are scored on benchmarks, but a high score does not say
whether a model learned biology or a shortcut such as GC content, length or
leaked sequences. This project builds a diagnostic framework, not another
leaderboard. It asks two questions:

1. **Is the dataset measuring what we think?** (dataset QC)
2. **What did the model learn?** (model diagnostics)

## Where this repository fits

This repository is part of the [Genomic Benchmarks](https://genomic-benchmarks.github.io/)
ecosystem. It builds what the hackathon needs and reuses the rest:

![Dataset recipes (WP1a, this repository) feed genomic-benchmarks-data, which serves load_dataset() to the model adapters (WP2, this repository), and genomic-benchmarks-qc (WP1b), which produces QC reports and QC features. Adapters and QC both feed the diagnostics (WP3, this repository).](docs/img/work-packages.png)

- **Dataset recipes** turn published RNA data (splicing, RBP binding,
  translation, RNA modification, structure) into datasets in the
  `genomic-benchmarks-data` format.
- **[`genomic-benchmarks-data`](https://github.com/genomic-benchmarks/genomic-benchmarks-data)**
  serves every dataset through `load_dataset()`: the new ones from local disk,
  and its curated corpus of published collections.
- **[`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc)**
  checks each dataset for biases, duplicates and leakage a model could exploit.
  New checks the RNA tasks need are contributed there.
- **Model adapters** handle everything model-specific (U/T alphabet, length
  limits, tokenization), so the datasets stay model-agnostic.
- **Diagnostics** ask what the embeddings encode: can GC, length or structure be
  read out of them, do models beat a baseline built from QC features alone, and
  how much does a score move on QC-cleaned splits?

Related: [`genomic-benchmarks-audit`](https://github.com/genomic-benchmarks/genomic-benchmarks-audit)
publishes the QC results for the existing corpus, and
[`genomic-benchmarks-leaderboard`](https://github.com/genomic-benchmarks/genomic-benchmarks-leaderboard)
scores models on it.

This repository is temporary. After the hackathon it is archived, and its
results move to the repositories above.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code and documentation: [Apache-2.0](LICENSE). Datasets, results and reports:
CC-BY 4.0, or the upstream license's terms where those apply. See [NOTICE](NOTICE).
