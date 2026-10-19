---
hide:
  - navigation
---

<span class="event-badge">7–11 December 2026 · Göttingen</span>

# Benchmarking and interpreting RNA foundation models

A project at the [5th BioHackathon Germany](https://www.denbi.de/de-nbi-events/2051-5th-biohackathon-germany),
organised by de.NBI and ELIXIR-DE.

RNA foundation models are scored on benchmarks, but a high score does not say
whether a model learned biology or a shortcut such as GC content, length or
leaked sequences. This project builds a diagnostic framework, not another
leaderboard.

[Join the project](https://www.denbi.de/de-nbi-events/2051-5th-biohackathon-germany){ .md-button .md-button--primary }
[Browse the issues](https://github.com/genomic-benchmarks/biohackathon-germany-2026-rna-fm/issues){ .md-button }

## Two questions

<div class="grid cards" markdown>

-   :material-database-search:{ .lg .middle } **Is the dataset measuring what we think?**

    ---

    Dataset QC: check each benchmark for biases, duplicates and leakage a
    model could exploit, before any model is trained on it.

-   :material-brain:{ .lg .middle } **What did the model learn?**

    ---

    Model diagnostics: can GC, length or structure be read out of the
    embeddings, do models beat a baseline built from QC features alone, and
    how much does a score move on QC-cleaned splits?

</div>

## Where this project fits

The project is part of the [Genomic Benchmarks](https://genomic-benchmarks.github.io/)
ecosystem. It builds what the hackathon needs and reuses the rest:

[![Dataset recipes (WP1a, this repository) feed genomic-benchmarks-data, which serves load_dataset() to the model adapters (WP2, this repository), and genomic-benchmarks-qc (WP1b), which produces QC reports and QC features. Adapters and QC both feed the diagnostics (WP3, this repository).](img/work-packages.png)](img/work-packages.png)

- **Dataset recipes** turn published RNA data (splicing, RBP binding,
  translation, RNA modification, structure) into datasets in the
  `genomic-benchmarks-data` format.
- **[`genomic-benchmarks-data`](https://github.com/genomic-benchmarks/genomic-benchmarks-data)**
  serves every dataset through `load_dataset()`.
- **[`genomic-benchmarks-qc`](https://github.com/genomic-benchmarks/genomic-benchmarks-qc)**
  checks each dataset. New checks the RNA tasks need are contributed there.
- **Model adapters** handle everything model-specific (U/T alphabet, length
  limits, tokenization), so the datasets stay model-agnostic.
- **Diagnostics** ask what the embeddings encode.

## Get involved

Read the [contributing guide](https://github.com/genomic-benchmarks/biohackathon-germany-2026-rna-fm/blob/main/CONTRIBUTING.md),
pick an [issue](https://github.com/genomic-benchmarks/biohackathon-germany-2026-rna-fm/issues),
or [register for the hackathon](https://www.denbi.de/de-nbi-events/2051-5th-biohackathon-germany).
