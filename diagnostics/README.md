# Diagnostics

What did the model learn? Each diagnostic reads cached embeddings, never a model
directly, and reads all data through `load_dataset`. All of them fit and score
their probes as [PROBE.md](PROBE.md) says, and write their numbers in its
output format.

In code, `load_embeddings` in [`shared/cache.py`](../shared/cache.py) gives the
rows of a split and their cached embeddings. `probe`, `difference`,
`result_rows` and `write_results` in [`shared/probe.py`](../shared/probe.py)
fit, compare and write.

Each diagnostic is a command, run from the repository root once
`shared.embed` has embedded the dataset. It takes the model, the collection
and the dataset (both datasets, for one that compares two):

```bash
uv run python -m diagnostics.<diagnostic> <model> <collection> <dataset> [--variant <variant>]
```

It writes `results.tsv` and `run.json` (the commit, whether the code had
uncommitted changes, and when it ran) to
`results/<diagnostic>/<model>/<variant>/<collection>/<dataset>/` under the data
root, and replaces what an earlier run wrote there. `python -m shared.report`
joins all of them into `report/results.tsv`. So far, only `residual` exists.

## Confounder decodability

**Question.** Can GC content, length or MFE be read out of the embeddings?

- **Targets**: sequence properties of each row, from `genomic-benchmarks-qc`:
  `gc` (GC fraction) and `length` (log10 of the length in nucleotides), and
  `mfe` once gb-qc computes it. A property that is the same for every train row
  (fixed-length windows, for example) is skipped.
- **Probe**: a regression probe from the embedding to the property, on the
  dataset's own splits.
- **Writes**: `score`. Primary: `score`, as R².
- **Reading it**: a property that almost any embedding encodes, such as GC
  content, means something only next to the controls. A high score shows that
  the property is in the embedding, not that a label probe uses it.

## Residual signal

**Question.** Does a model beat the baseline built from QC features alone?

- **Baseline**: the per-row features that gb-qc compares between classes:
  length, nucleotide frequencies and dinucleotide frequencies (GC content is
  their sum), plus MFE once gb-qc computes it. They go through the probe
  protocol as one more model, `qc_features`.
  [`shared/qc_features.py`](../shared/qc_features.py) computes them: log10 of
  the length, and the frequencies over the bases of the train split.
- **Probes**: label probes on the embedding, on the QC features, and on both
  side by side.
- **Writes**: `score` for the embedding and for `qc_features`, `score_joint`
  for both side by side, `gain` (the embedding's score minus the baseline's)
  and `gain_joint` (the joint score minus the baseline's), each for every
  metric of the label. Primary: `gain`. The differences are bootstrapped
  paired. The baseline's `score` goes to its own folder,
  `results/residual/qc_features/default/<collection>/<dataset>/`, so that the
  report holds it once however many models ran. `qc_features` as the model
  runs the baseline alone.
- **Reading it**: a `gain` at or below zero means the label probe finds
  nothing the QC features don't already give. A `gain_joint` above zero means
  the embedding adds something, even where it doesn't beat the baseline on its
  own.

## Debiasing gap

**Question.** How much does a score move from the original splits to QC-cleaned
ones (matched negatives, grouped splits)?

- **Inputs**: the original dataset and its cleaned counterpart. The cleaned one
  is a dataset of its own, built by a recipe and read through `load_dataset`.
- **Probes**: label probes on each dataset, for the model and for
  `qc_features`.
- **Writes**: `score` on each dataset, and `gap` (the original score minus the
  cleaned one). The two test splits hold different rows, so each is resampled
  on its own. Primary: `gap`.
- **Reading it**: compare the model's gap with the baseline's. If the cleaning
  removed the shortcut, the baseline's gap is large, and a model with a similar
  gap relied on the same shortcut. Part of any gap is that the cleaned task is
  a different, often harder one.

## Leakage cost

**Question.** How much does a score move when leaked test sequences are
removed?

- **Inputs**: the test rows for which gb-qc's Data Leakage check finds a
  near-identical train sequence, at its default similarity threshold. gb-qc
  exports these hits in its split report (`mmseqs/mmseqs2_search_result.tsv`),
  but by row position, not by `id`.
- **Probe**: the label probe, fitted once, scored on the whole test split and
  on its unleaked rows.
- **Writes**: `score`, `score_unleaked`, and `cost` (the first minus the
  second, bootstrapped paired). Primary: `cost`.
- **Reading it**: a large `cost` means part of the score comes from
  near-copies of training sequences, not from generalisation.
