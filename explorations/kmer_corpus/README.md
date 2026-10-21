# The k-mer control on the RNA datasets of genomic-benchmarks-data

The first run of the shared code on released data. For each dataset of
[`genomic-benchmarks-data`](https://github.com/genomic-benchmarks/genomic-benchmarks-data)
with `molecular_level` RNA, it embeds the sequences with the k-mer control
([`models/kmer`](../../models/kmer/)) and fits the label probe of
[`PROBE.md`](../../diagnostics/PROBE.md). The score shows how far k-mer
composition alone goes on each dataset: a model has to beat it.

Run it from the repository root. It takes about 15 minutes on 4 CPUs, most of
it for the largest mRNABench datasets:

```bash
uv run python -m explorations.kmer_corpus.run
```

It writes `results.tsv`, in the format of "Output" in `PROBE.md`. Of the 35
datasets, it skips two of miRBench: `AGO2_eCLIP_Klimentova2022` has no train
split, and `AGO2_eCLIP_Manakov2022` has 2.5 million train rows. It drops the
rows without a label: 7 train rows and 2 test rows of
`mRNABench/mrl-sample-egfp-m1pseudo`.

## What it shows

From the run of 21 October 2026, on genomic-benchmarks-data at commit
`e64ec00`. The scores are on the test split, with 95% intervals.

- **Composition almost solves some tasks.** `demo_coding_vs_intergenomic_seqs`
  reaches AUROC 0.95 [0.95, 0.95]. BEACON `Isoform` and `MeanRibosomeLoading`
  and the six `mrl-sample-*` datasets of mRNABench reach Spearman 0.61 to
  0.73. mRNABench `mrl-sugimoto`, also ribosome loading, reaches only 0.19.
- **No k-mer signal** in the six `poly_a_*` datasets of OmniGenBench (AUROC
  0.46 to 0.51) and in miRBench `AGO2_CLASH_Hejret2023` (0.43). For five of
  them the probe chose the largest alpha, 10^6, so it predicts almost a
  constant. Hejret is below 0.5 already in 5-fold cross-validation on train
  (0.45), so its low score doesn't come from a difference between the splits.
- **Train and test disagree** in OmniGenBench's splicing datasets. In 5-fold
  cross-validation on train, the probe reaches AUROC 0.86 (donor) and 0.80
  (acceptor). On test, it reaches 0.41 [0.38, 0.45] and 0.55 [0.51, 0.58]. For
  donor sites, the k-mers that separate the classes in train separate them the
  other way in test. The two splits may come from different sources or
  different negative sampling: a lead for gb-qc.
- **The alpha grid**: the chosen alpha is at an end of the grid for 8
  datasets. It is 10^6 for the five without signal, and 10^-3 for BEACON
  `Isoform`, mRNABench `mrl-sample-varying` and
  `translation-efficiency-human`, which could use a smaller one.
