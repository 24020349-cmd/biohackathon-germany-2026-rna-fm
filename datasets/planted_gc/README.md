# planted_gc

Whether a synthetic RNA sequence contains the motif UGCAUG, predicted from the
sequence, with GC content planted as a shortcut.

## Biological question

None: this is a test of the diagnostics, with a known answer. The label is
the motif, and GC content predicts it without the motif. A diagnostic that
works must find the shortcut. With the k-mer control
([`models/kmer`](../../models/kmer/)), a run of the probe protocol by hand
gave:

- **Confounder decodability**: GC content can be read out of the k-mer
  control (R² 1.00), and length can't (R² about 0).
- **Residual signal**: the QC features score an AUROC of 0.84, mostly from GC
  content. The k-mer control scores 0.93, because its 4-mers see part of the
  motif.
- **Debiasing gap**: on [`planted_gc_matched`](../planted_gc_matched/), its
  GC-matched counterpart, the QC features fall to 0.63 and the k-mer control
  to 0.87. The QC features have the larger gap.

It is also the test data for the end-to-end smoke test: it is small, and the
recipe downloads nothing.

## Source

- Publication: none
- Data: none. `recipe.py` generates every sequence from a fixed seed
- Processing level: L3 task-ready

## Input

`sequence`: a random RNA sequence of 100 to 300 nucleotides, in A, C, G and U,
upper case. Each nucleotide is G or C with the sequence's GC content as the
probability, and then either one with equal probability; the same holds for A
and U.

## Label

`label`, binary:

- `1`: the sequence contains UGCAUG, the RBFOX binding motif, used here as a
  plain signal. It is put at a random position, once.
- `0`: the sequence doesn't contain UGCAUG. A sequence that contains it by
  chance is drawn again.

Each label has a probability of 0.5.

## Splits

Random: train 2,000, validation 500 and test 500 rows, generated one after the
other from seed 0. With random sequences of this length, no test sequence is
near-identical to a train sequence.

## Metric

AUROC: the classes are balanced, and AUROC is the probe protocol's primary
metric for a binary label.

## Known confounders

- **GC content, planted**: drawn uniformly from 0.45 to 0.65 for positives, and
  from 0.35 to 0.55 for negatives. On its own it gives an AUROC of 0.83.
- **The motif's own nucleotides**: the motif fixes six nucleotides of a
  positive, and so changes its dinucleotide frequencies a little. On
  GC-matched rows, they still give an AUROC of about 0.6.
- Length is drawn the same way for both labels, and is not a confounder.

## License

The recipe generates the data and downloads nothing, so there is no upstream
license.

- This dataset: CC BY 4.0
