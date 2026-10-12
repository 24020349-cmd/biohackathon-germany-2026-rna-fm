# MaPSy

Predict how an exonic disease mutation changes splicing efficiency: the allelic log2 ratio of mutant vs wild-type spliced product, or a binary exonic splicing mutation (ESM) call. The input is the wild-type and mutant sequence of a 170 nt exon-with-flanks minigene insert.

**Status:** candidate. Regression (log2 allelic ratio, in vivo and/or in vitro) or binary classification (ESM) on ref/alt pairs. It needs a variant-pair representation, so it does not fit the current one-sequence-per-row QC as-is.

## Biological question
Does a coding variant (mostly missense or nonsense, from HGMD) disrupt splicing, and by how much? To solve it, a model has to know:
- exonic splicing enhancers and silencers
- splice-site strength near the exon ends
- how a single substitution shifts spliceosome assembly

Having two assay systems adds a question: can the model separate the effects seen in cells (HEK293T) from those in a cell-free nuclear extract (HeLa)?

## Source
- Publication: Soemedi et al. 2017, Nature Genetics 49:848–855, https://doi.org/10.1038/ng.3837. NIH author manuscript: https://pmc.ncbi.nlm.nih.gov/articles/PMC6679692/
- Data:
  - The paper's data statement points to http://fairbrother.biomed.brown.edu/ESM_browser/. That URL did not respond when checked on 2026-09-25, and the Wayback Machine has no snapshot.
  - Practical source: the CAGI5 MaPSy training table and test files, mirrored in the MMSplice analysis repo at https://github.com/gagneurlab/MMSplice_paper/tree/master/data/mapsy:
    - `mapsy.txt`: training table with sequences, counts and labels
    - `CAGI_entire_file_testing_set_processed.txt`: test inputs
    - `MaPsyCAGI_entire_file_test_set_answers.txt`: test answers
  - The CAGI challenge page (https://genomeinterpretation.org/cagi5-mapsy.html) has data for registered users only.
  - The NIHMS supplement has 2 xlsx files (46 KB and 31 KB). TODO: check whether they contain the per-variant data (probably not, given the size).
  - MMSplice's Additional file 2 ("MaPSy splicing efficiency data", CSV, 3 KB) is too small to be the full table (https://doi.org/10.1186/s13059-019-1653-z).
- Processing level: L3 task-ready, via the CAGI/MMSplice tables: per-pair counts, log2 ratios, an ESM label and both full sequences. The canonical upstream host is gone, though.

## Input
- Each construct is a 170-mer genomic fragment: the exon, ≥55 nt of upstream intron and ≥15 nt of downstream intron (paper). It was synthesised on Agilent oligo pools as a wild-type/mutant pair.
- In `mapsy.txt`, `WT_SEQ` and `MUT_SEQ` are 200 nt. That includes the constant primer flanks `CTTATGCGAACGTGA…` and `…AAAGGATTGCTGCTC`, 15 nt each, identical in all rows (our check).
- Exon length ranges from 11 to 99 nt (median 74, from the `Exon_Start` and `Exon_End` columns; our computation).
- Alphabet as upstream provides it: DNA, A/C/G/T only, no N.
- Ref and alt: both are given as full sequences in the same row. All pairs have equal length, so the training table contains only substitutions (our check).
- Coordinates: hg19 (`chr`, `Exon_Start`, `Exon_End`, `strand`).
- Variant sources:
  - Training: 4,964 published variants, HGMD accessions (IDs `CM…` and `HM…`).
  - Test: 797 variants named by genomic coordinates. TODO: check their source.
- Assays:
  - in vivo: 3-exon minigene with a CMV promoter and adenovirus exons, transfected into HEK293T, three replicates
  - in vitro: 2-exon construct spliced in HeLa-S3 nuclear extract, two replicates
  - Replicate counts are from the paper.

## Label
- Columns in `mapsy.txt`:
  - read counts: `Vivo_WT_Spliced`, `Vivo_MUT_Spliced`, `Vivo_WT_Input`, `Vivo_MUT_Input`, and the same four for `Vitro_*`
  - `log2_vivo_ratio`, `log2_vitro_ratio`
  - `ESM` (0/1)
- Units: We verified from the file that log2_vivo_ratio = log2[(MUT_spliced / MUT_input) / (WT_spliced / WT_input)], i.e. log2 allelic ratio of splicing efficiency (mutant vs wild type), unitless.
- ESM definition: ≥1.5-fold allelic change and a two-sided Fisher's exact test at 5% FDR, in both in vitro and in vivo (CAGI page; paper).
- Replicates: only pooled counts appear in the table. TODO: check whether per-replicate counts exist anywhere.
- Label problems we found:
  - `log2_vivo_ratio` has 378 ±inf and 132 NaN values; `log2_vitro_ratio` has 103 ±inf and 73 NaN. Both come from zero counts, so the recipe needs a pseudocount or a filter.
  - The in vivo and in vitro ratios correlate at Spearman 0.54.
  - Training rows: 4,951 of the 4,964 published, with 440 ESMs. The paper reports ~10% (513/4,964) as splicing-altering. TODO: reconcile the counts.
  - Test: the CAGI assessment reports 44 ESMs among 796 variants (https://pmc.ncbi.nlm.nih.gov/articles/PMC6744318/).

## Task type
Regression on a ref/alt pair (log2 allelic ratio). Recommended: in vivo as the primary target. Other framings:
- Multi-label regression over in vivo and in vitro. This is what CAGI asked for, along with an ESM probability.
- Binary classification (ESM). This is heavily imbalanced (~9% positives) and uses a double threshold.

Beyond the current QC tool, this needs:
- ref/alt variant pairs
- optionally two assay targets as multi-label
- a group key (exon), since several variants share one wild-type exon
- handling of infinite ratios

## Splits
- Upstream (CAGI5): train = 4,964 published variants, test = 797 new variants with labels withheld at the time (CAGI page). The test answer key is in the MMSplice repo.
- The train and test sets share no exons by (chr, start, end) (our check).
- Within the training set, there are 1,870 unique wild-type sequences for 4,951 rows: median 1, max 43 variants per exon.
- Ignore the `test` column in `mapsy.txt`. It is MMSplice's own internal split (3,762 False / 1,062 True / 127 NaN), not CAGI's.
- Recommendation: use the CAGI train/test split, and group any validation split by exon.
- Leakage risk: variants of the same exon in train and test under random splits, plus homologous exons. TODO: check sequence similarity between train and test exons.

## Metric
- Regression: Pearson and Spearman correlation on the log2 ratio. MMSplice reports R = 0.37 in vivo on the test set (https://pmc.ncbi.nlm.nih.gov/articles/PMC6396468/).
- ESM classification: CAGI5 used AUC-ROC, an "overall agreement" score, and odds ratios with Fisher's test at several thresholds (https://pmc.ncbi.nlm.nih.gov/articles/PMC6744318/). Use AUPRC for ESM, given the imbalance.

## Known confounders
- **Input/count depth.** Ratios from low-count pairs are noisy or infinite, so read depth predicts label magnitude. Filter on minimum counts.
- **Wild-type baseline splicing efficiency.** Exons that splice poorly in the reporter have compressed or noisy ratios. The WT spliced/input ratio is a per-exon baseline feature.
- **Exon identity.** Up to 43 variants per exon. Per-exon means may explain much of the variance.
- **Variant class and position.** Nonsense vs missense, and distance to the exon ends (`donor`/`acceptor` columns, `Exon_Pos`). Variants near splice sites have larger effects.
- **Library design.**
  - Disease-mutation (HGMD) selection enriches haploinsufficient genes.
  - Short exons only: the whole exon plus ≥55/15 nt of intron must fit in 170 nt, so exon length is truncated at ≤99 nt.
  - The minigene context is artificial.
- **Assay system.** In vivo HEK293T and in vitro HeLa extract agree only moderately (ρ 0.54). Their difference partly reflects NMD-independent vs cellular effects.
- **Annotation features in the table.** SIFT, PolyPhen, CADD and phastCons are included and must not be used as model inputs. CADD/conservation might predict ESM status without any splicing biology.
- **GC.** Not reported upstream. TODO: compute with gb-qc.

## License
- Soemedi et al. is in Nature Genetics, not open access. The PMC copy is an NIH author manuscript. No data licence is stated on the PMC page (https://pmc.ncbi.nlm.nih.gov/articles/PMC6679692/).
- CAGI: the data were released "subject to the CAGI data use agreement" (https://pmc.ncbi.nlm.nih.gov/articles/PMC6744318/). The DUA forbids sharing unreleased data and any commercial use (http://genomeinterpretation.org/data-use-agreement.html).
- MMSplice_paper repo: Apache-2.0 per the GitHub API. That licence covers the repo, but the data are third-party (Fairbrother lab via CAGI).
- HGMD: variant IDs and positions derive from HGMD, a licensed database (public version limited). TODO: check whether redistributing HGMD accession IDs is allowed. Dropping the IDs and keeping only coordinates and sequences may be needed.
- Redistribution: unclear. Treat as recipe-only until the Fairbrother lab or CAGI confirm.

## Triage notes
- Size:
  - train: 4,951 rows, `mapsy.txt` about 3.3 MB
  - test: 797 rows, about 0.5 MB each for inputs and answers
- Format: CSV (train, test inputs); TSV without a header (test answers).
- Effort: medium.
  - The data are task-ready, but the canonical source is offline, so we would depend on a third-party mirror.
  - The test-answer columns are undocumented (no header). TODO: map the columns against the MMSplice notebook `code/Figure4/MaPSy_test.ipynb`.
  - The recipe needs pseudocounts or filters for the infinite values and ref/alt pairs.
  - The license is unclear.
- Open questions:
  - Can the Fairbrother lab provide an official current copy, and a licence?
  - Primary target: in vivo, in vitro, or ESM?
  - Keep only SNVs from the HGMD set (all are substitutions anyway)?
  - Is there overlap with the Vex-seq exons, if both datasets are used?
