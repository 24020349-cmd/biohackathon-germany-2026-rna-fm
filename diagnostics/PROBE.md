# Probe protocol

Every diagnostic answers its question with the same kind of probe, fitted and
scored the same way. That is what makes results comparable across models,
datasets and participants. Change this file first, then the code, never the
other way round. What each diagnostic probes, and which of its numbers is the
primary one, is in [README.md](README.md).

## The probe

A probe is a linear model fitted on frozen embeddings to predict a target: the
dataset's label, or a sequence property such as GC content. It measures what an
embedding makes readily available. A more flexible probe can learn the task
from almost any input, and then says little about the model.

- **Features**: the cached `sequence`-level embedding of each row, from one
  variant of one model (see [`models/README.md`](../models/README.md)). For a
  dataset with several sequence columns, the embeddings of the columns are put
  side by side, in `seq_col` order. Each feature is standardised with the mean
  and standard deviation of the train split.
- **Rows**: every row of the split that has a label. A row without a label is
  not a valid row: the probe leaves it out, in every split, and the diagnostic
  says how many rows it left out. `n_train` and `n_test` in the output count
  the rows used.
- **Classification**: logistic regression with an L2 penalty (scikit-learn
  `LogisticRegression`, `C = 1 / alpha`), multinomial for more than two
  classes. Multi-label: one binary probe per label.
- **Regression**: ridge regression (scikit-learn `Ridge`).

## Fitting

1. For each `alpha` in 10⁻³, 10⁻², …, 10⁶, fit on the train split and score on
   the validation split, with the target's primary metric. A dataset without a
   validation split uses 5-fold cross-validation on train instead, stratified
   for classification, and scores each `alpha` by its mean over the folds.
2. Keep the `alpha` that scores best, and the probe fitted on train with it.
3. Score that probe once on the test split.

Nothing is chosen on the test split. A chosen `alpha` at either end of the
grid means the grid was too narrow: report it.

## Metrics

| Target | Primary | Also reported |
|---|---|---|
| Binary label | AUROC | AUPRC |
| Multi-class label | Macro AUROC, one class against the rest | Accuracy |
| Multi-label | Macro AUROC over the labels | |
| Continuous label | Spearman | Pearson, R² |
| Sequence property | R² | Spearman |

For a binary label, AUPRC takes the larger of the two labels as the positive
class: 1 of 0 and 1.

## Uncertainty

- **Intervals**: 95% percentile bootstrap over the test rows, 1,000 resamples.
  A resample on which the metric is undefined (one class only) is drawn again.
- **Seed**: everything that draws random numbers (folds, resamples) uses seed
  0. Every model and baseline scored on the same test rows therefore sees the
  same resamples.
- **Differences** between two scores on the same test rows (a model against
  the baseline, the whole test split against its unleaked rows) are
  bootstrapped paired: the difference is computed on each resample.
- **Repeats**: none. With fixed folds, the fits are deterministic.

## Controls

A score means little on its own. GC content, for example, can be read from
almost any embedding, including that of an untrained model. So every
diagnostic also runs on two control embeddings, which come through the adapter
contract like any model:

- **k-mer frequencies**: an adapter with no model, [`models/kmer`](../models/kmer/).
- **Random weights**: a variant of the model's own adapter, with the
  architecture of the trained model and untrained weights.

A model's result is always reported next to its controls.

## Nucleotide-level tasks

- One probe row per nucleotide that has a label. Nucleotides without a label
  (NaN) are skipped.
- Folds and bootstrap resamples take whole sequences, because the nucleotides
  of one sequence are not independent.
- A metric is computed over all scored nucleotides of the test split together.

## Output

Each diagnostic writes one tab-separated file, `results.tsv`, with one row per
number:

| Column | What it holds |
|---|---|
| `diagnostic` | `decodability`, `residual`, `debiasing` or `leakage` |
| `collection`, `dataset`, `split_hash` | The test split the number comes from. For a difference between two datasets, the first one |
| `model`, `variant` | The adapter and its variant, or `qc_features` for the QC-feature baseline |
| `target` | `label`, or the sequence property (`gc`, `length`, …) |
| `quantity` | What the number is. [README.md](README.md) lists each diagnostic's |
| `metric` | `auroc`, `spearman`, `r2`, … |
| `value`, `ci_low`, `ci_high` | The estimate and its 95% interval |
| `alpha` | The chosen regularisation strength. Empty for a difference |
| `n_train`, `n_test` | The rows used (nucleotides, at nucleotide level) |
