# RiboNN translation efficiency atlas (with translation MPRA options)

Predict the translation efficiency (TE) of an endogenous mRNA in many human (or mouse) cell types from its full transcript sequence (5' UTR + CDS + 3' UTR).

**Status:** candidate. Multi-label regression (78 human cell-type TEs), or plain regression on `mean_te`. The `mean_te` framing fits the current one-sequence-per-row QC as-is, but the sequences are long (median 3.4 kb, max 12.3 kb), which most RNA foundation models cannot take without chunking.

## Biological question
How much does the mRNA sequence itself determine how efficiently a transcript is translated? To solve this, a model has to know several things:
- 5' UTR features: uAUGs/uORFs, Kozak context, structure near the cap, TOP motifs
- CDS features: codon and tRNA-adaptation effects, and how ribosome processivity depends on CDS length
- weaker 3' UTR effects

It must also know how these combine across cell types. The paper estimates the per-nucleotide information density of 5' UTR, CDS and 3' UTR at about 67%, 31% and 2% (https://doi.org/10.1101/2024.08.11.607362).

## Source
- Publication: Zheng et al. 2025, Nature Biotechnology 44:783–796, https://doi.org/10.1038/s41587-025-02712-x. Preprint: https://doi.org/10.1101/2024.08.11.607362
- The TE estimation is in a companion paper: Liu et al. 2025, "Translation efficiency covariation identifies conserved coordination patterns across cell types", https://doi.org/10.1038/s41587-025-02718-5
- Data: Supplementary Tables 1 (human) and 2 (mouse) of the Nature Biotech article:
  - https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41587-025-02712-x/MediaObjects/41587_2025_2712_MOESM3_ESM.xlsx (human, 23 MB)
  - https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41587-025-02712-x/MediaObjects/41587_2025_2712_MOESM4_ESM.xlsx (mouse, 23 MB)
  - Downloaded 2026-09-25.
- The code repo https://github.com/Sanofi-Public/RiboNN has only an example file with **fake** TEs (per its README). Its pretrained weights are at https://zenodo.org/records/17258709.
- Processing level: L3 task-ready. One row per gene, with the full transcript sequence, region lengths, 78 cell-type TE columns, `mean_te` and a precomputed `fold` column.

## Input
- Each sequence is one transcript per gene (10,348 human rows; no duplicate `tx_id` or `SYMBOL`, our check). The transcript is given as `tx_sequence`, with `utr5_size`, `cds_size` and `utr3_size`. Ensembl versioned IDs (e.g. ENST00000342066.8). TODO: check which transcript was selected per gene and which Ensembl/GENCODE release was used.
- Alphabet as upstream provides it: DNA, A/C/G/T only, no N (our check on the human table).
- Length ranges in the human table (our computation):

  | Region | Min | Median | Max |
  |---|---|---|---|
  | Transcript | 303 | 3,372 | 12,275 |
  | 5' UTR | 20 | 166 | 5,140 |
  | CDS | 78 | 1,401 | 11,088 |
  | 3' UTR | 1 | 1,309 | 10,968 |

  `tx_sequence` length equals `tx_size` for every row, and 99.8% have ATG at `utr5_size`.
- The RiboNN tool itself excludes 5' UTRs longer than 1,381 nt and CDS + 3' UTR longer than 11,937 nt (README).
- Species: human (78 cell types/tissues) and mouse (10,869 rows, 68 cell types). The paper says 10,870 mouse genes.
- Endogenous transcripts, no variants.

## Label
- Columns: `TE_<cell type>` (78 in human, e.g. `TE_HEK293`, `TE_HeLa`) plus `mean_te`.
- Units: unitless. TE is defined as "the residual obtained from a compositional linear regression" of ribosome-profiling counts on RNA-seq counts per transcript and sample, after centered log-ratio normalisation (https://pmc.ncbi.nlm.nih.gov/articles/PMC12323635/).
  - Human `mean_te`: mean 0.25, SD 0.69, range −2.64 to 3.49 (our computation).
- Data origin: 1,076 human and 835 mouse ribo-seq datasets with matched RNA-seq, taken from 3,819 compiled datasets (RiboBase).
- Per-cell-type TE aggregates the samples of that cell type. TODO: check the exact aggregation over replicates/studies in Liu et al.
- Missing values: about 11% of the human TE cells are NaN (17.5% in mouse), because a gene is not expressed or not measured in that cell type.

## Task type
Recommended: regression on `mean_te`, one sequence per row. Alternatives:
- Multi-label regression over the 78 cell types. This is what RiboNN trains (multitask), and it needs NaN-masked loss and metrics.
- Regression on a single cell type (e.g. `TE_HEK293`), to compare with the MPRAs.

Beyond the current QC tool:
- the multi-label targets with missing values
- very long sequences, which need chunking/truncation in model adapters. Region-restricted variants (5' UTR only, 5' UTR + first N CDS nt) are possible framings but lose the CDS signal.

## Splits
- Upstream provides a `fold` column (0–9; ~950–1,110 genes each). The folds come from a random 10-fold split of transcripts, used for nested CV (90 models) (paper).
- The paper reports that removing test mRNAs highly homologous to training ones "led to highly similar r² values".
- Recommendation: use the provided folds as they are (e.g. folds 0–7 train, 8 validation, 9 test, or full 10-fold CV) for comparability. Add a paralog/gene-family-aware check with gb-qc sequence-similarity tooling.
- Leakage risk:
  - paralogs and shared UTRs across folds
  - human–mouse orthologs, if both species are used
  - label leakage through gene function: TE covaries with gene families (the companion paper's "TE covariation")

## Metric
Pearson r (and r²) plus Spearman, per cell type and for `mean_te`, which is what the paper reports. RiboNN's human mean-TE results: r = 0.79 in the preprint; r = 0.78 (r² = 0.62) as the article is summarised on PMC. Its mouse result is r = 0.74–0.78, depending on the version (https://pmc.ncbi.nlm.nih.gov/articles/PMC12323635/, https://doi.org/10.1101/2024.08.11.607362). TODO: take the final values from the published article.

## Known confounders
- **Length.** In the human table, `mean_te` correlates with CDS length at Spearman −0.55, with transcript length at −0.32, with log 5' UTR length at −0.28, and with transcript GC at −0.16. The length features can be computed from the table without any sequence model, so a length-only baseline is essential.
- **uAUGs/uORFs and Kozak context.** Known strong determinants; count features should form part of the QC baseline.
- **Codon usage / GC3.** Correlates with expression level and tissue specificity.
- **Batch and study.** TE per cell type pools many studies with different ribo-seq protocols (nuclease, library prep, depth), and cell types are confounded with studies. The compositional regression removes some of this bias, not all.
- **Expression level and missingness.** NaNs are not random (lowly expressed genes are missing), and TE estimates are noisier for low-count genes.
- **Transcript choice.** One transcript per gene, so the 5' UTR isoform may not be the one actually translated in each cell type.
- **Gene family / functional class.** For example, TOP mRNAs (ribosomal proteins) have characteristic TE. A model can learn gene identity rather than regulatory grammar.

## License
- Article: Springer Nature holds exclusive rights ("Rights and permissions" section of https://www.nature.com/articles/s41587-025-02712-x), so it is not CC-licensed.
- The data availability statement says: "We provide the processed data without restriction in supplementary tables herein." No explicit licence is given for the tables. TODO: ask the authors (Agarwal/Cenik) for an explicit licence (e.g. CC BY) before redistributing.
- Code and weights: Sanofi non-commercial academic licence ("for academic research purposes only and for non-commercial uses only"), per `LICENSE` and `MODEL WEIGHTS LICENSE.txt` at https://github.com/Sanofi-Public/RiboNN. This matters only if RiboNN is used as a model, not for the dataset.
- Redistribution: plausible, given "without restriction", but unconfirmed. Recipe-only until clarified.

## Translation MPRA options (alternatives or companions)
- **Sample et al. 2019, "Optimus 5-Prime"** (https://doi.org/10.1038/s41587-019-0164-5).
  - Design: polysome profiling in HEK293T of in vitro transcribed mRNA. Each 5' UTR is a 25 nt fixed sequence plus a 50 nt random region upstream of eGFP. The label is mean ribosome load (MRL) = Σ(relative fraction counts × ribosomes per fraction).
  - Size: 280,000 random UTRs. The standard split holds out as test the 20,000 sequences with the highest read counts; train on the remaining 260,000. The paper reports r² = 0.93 on this test set.
  - Other libraries:
    - pseudouridine and m1Ψ chemistries, 2 replicates each
    - mCherry CDS
    - a designed library of 35,212 native human 5' UTRs (50 nt before the start codon) plus 3,577 ClinVar SNVs, with a `mother` column giving ref/alt pairs
    - a 25–100 nt variable-length library
  - Files: GEO GSE114002 (public 3 May 2018; filelist https://ftp.ncbi.nlm.nih.gov/geo/series/GSE114nnn/GSE114002/suppl/filelist.txt). There are 10 gzipped CSVs, 15–77 MB each (e.g. `GSM3130435_egfp_unmod_1.csv.gz`, 64 MB). Columns: `utr`, fractions 0–13, `total_reads`, `rl` (= MRL) (header checked).
  - Paper method details from https://pmc.ncbi.nlm.nih.gov/articles/PMC7100133/.
  - Licence: not stated on GEO. The code repo https://github.com/pjsample/human_5utr_modeling is GPL-3.0 (code only). Status: L3, easy, Regression. Main confounders are uAUG presence/frame, the fixed 5' flank, and read depth (the test set is the high-coverage subset).
- **Castillo-Hair et al. 2024** (https://doi.org/10.1038/s41467-024-49508-2): polysome profiling of randomized 5' UTR libraries in three cell types, whose performance was highly correlated across cell types (abstract). This is a candidate multi-label regression. TODO: find the GEO accession, library sizes and licence (the article is Nature Communications, likely CC BY; unverified).
- **Cao et al. 2021** (https://doi.org/10.1038/s41467-021-24436-7): ~12,000 natural and synthetic 5' UTRs screened by recombinase-mediated integration, with protein-expression readout from a CMV promoter. TODO: find the data location, cell lines and label definition.
- Recommendation: RiboNN is the endogenous, multi-cell-type, full-transcript task. Sample 2019 is the clean, synthetic, 5' UTR-only task. They test different things, so taking both lets the diagnostic contrast endogenous TE confounders (length, gene family) with design-controlled MPRA ones.

## Triage notes
- Size:
  - RiboNN: human 10,348 × 88 columns and mouse 10,869 × 78, two xlsx files of about 23 MB each.
  - Sample 2019: 10 CSV.gz, 411 MB total tar.
- Format: XLSX (RiboNN supplementary tables); CSV.gz (Sample GEO).
- Effort:
  - RiboNN: easy for the data (one table with folds). It becomes medium once we decide the sequence window, deal with the long sequences in model adapters, and handle multi-label NaN masking.
  - Sample 2019: easy.
- Open questions:
  - Is `mean_te` or multi-cell-type the primary target? Human only, or also mouse?
  - Full transcript, or region-restricted input, given model context limits (most RNA FMs take ≤1–8 kb)?
  - Can we get an explicit data licence from the authors?
  - How does `mean_te` treat NaNs (mean over available cell types)? TODO: verify.
  - Which MPRA(s) to include alongside, and are their licences clear?
