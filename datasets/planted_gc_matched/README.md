# planted_gc_matched

Whether a synthetic RNA sequence contains the motif UGCAUG, predicted from the
sequence, on the rows of [`planted_gc`](../planted_gc/) with its GC shortcut
removed.

## Biological question

None: this is `planted_gc`'s cleaned counterpart, the test of the debiasing
gap. Its rows are those of `planted_gc`, subsampled so that both labels have
the same GC content, as matching negatives to positives cleans a real dataset.
With the k-mer control ([`models/kmer`](../../models/kmer/)), a run of the
probe protocol by hand gave:

- **Debiasing gap**: from `planted_gc` to this dataset, the QC features fall
  from an AUROC of 0.84 to 0.63 (gap 0.22), and the k-mer control from 0.93 to
  0.87 (gap 0.06). GC content alone falls from 0.83 to 0.50. The QC features
  relied on the shortcut. The k-mer control's 4-mers see part of the motif, so
  its gap is small.
- **Confounder decodability**: GC content can still be read out of the k-mer
  control (R² 1.00), and length can't (R² about 0). Matching removes the link
  between GC content and the label, not GC content itself.

## Source

- Publication: none
- Data: none. `recipe.py` takes the rows of `planted_gc`, whose recipe
  generates them from a fixed seed
- Processing level: L3 task-ready

## Input

`sequence`: as in `planted_gc`, a random RNA sequence of 100 to 300
nucleotides, in A, C, G and U, upper case.

## Label

`label`, binary, as in `planted_gc`:

- `1`: the sequence contains UGCAUG.
- `0`: the sequence doesn't contain UGCAUG.

## Splits

Each split of `planted_gc`, subsampled on its own, so a row stays in its
split. The GC content of a row (the fraction of G and C, the motif included)
puts it in a bin of width 0.01. In each bin, the recipe keeps as many rows of
each label as the label with fewer rows has there. It chooses them at random
from seed 0, and the rows keep their order. That leaves train 980, validation
228 and test 248 rows, half of each label: about half of `planted_gc`.

## Metric

AUROC: the classes are balanced, and AUROC is the probe protocol's primary
metric for a binary label. It is also `planted_gc`'s metric, so the two scores
can be compared.

## Known confounders

- **GC content, matched**: in each bin of width 0.01, both labels have the
  same number of rows. On its own, GC content gives an AUROC of 0.50.
- **The motif's own nucleotides**: the motif fixes six nucleotides of a
  positive, and so changes its dinucleotide frequencies a little. They are why
  the QC features still give an AUROC of 0.63.
- **A smaller train split**: 980 rows instead of 2,000, so part of any gap is
  less training data, not the shortcut.
- Length is drawn the same way for both labels, and is not a confounder.

## License

The recipe generates the data and downloads nothing, so there is no upstream
license.

- This dataset: CC BY 4.0
