# RNA modification (epitranscriptomics): candidate survey

Whether a nucleotide in its transcript context carries a given modification (m6A, Ψ, m5C, …), or what its stoichiometry is, predicted from a fixed-length sequence window centred on the candidate site.

**Status:** candidate area (no dataset yet). We surveyed five sources below. Recommendation: **BEACON/MultiRM Modif (m6A slice, Binary classification)** as the fast starter and QC showcase, plus **GLORI HEK293T stoichiometry (Regression)** as the better-controlled m6A task. Both fit the current QC tool: one sequence per row, scalar label.

## Biological question
Which sequence and structural context makes a writer complex (e.g. METTL3–METTL14 for m6A, PUS enzymes for Ψ, NSUN for m5C) modify a specific nucleotide, and how much. A model that really solved it would go beyond the consensus motif, e.g. DRACH for m6A. It would capture:
- context-dependent writer recruitment;
- local structure and accessibility;
- exon-junction-complex exclusion near splice junctions;
- position in the transcript (e.g. m6A enrichment near stop codons and 3′ UTRs).

The core diagnostic question is whether a model beats a motif + base-identity + GC baseline.

## Source

| # | Candidate | Publication | Data (URL, version) | Processing level |
|---|---|---|---|---|
| A | **BEACON "Modif" task** (MultiRM-derived, 12 modifications) | BEACON: Ren et al., NeurIPS 2024 D&B, [arXiv:2406.10391](https://arxiv.org/abs/2406.10391). Underlying data: Song et al. 2021 *Nat Commun* 12:4011, [doi:10.1038/s41467-021-24313-3](https://doi.org/10.1038/s41467-021-24313-3) | BEACON Google Drive `data/Modification/{train,val,test}.csv`, dated 6/12/24 (folder linked from https://github.com/terry-r123/RNABenchmark README: https://drive.google.com/drive/folders/19ddrwI8ycvIxkgSV3gDo_VunLofYd4-6). The original MultiRM `Data/data_12RM.h5` (1001-nt windows, per `Notebooks/RMdata_profile.ipynb` in https://github.com/Tsedao/MultiRM) is not in the repo. TODO: find where the h5 is hosted. | L3 task-ready (train/val/test CSV with sequence + label) |
| B | **GLORI** (m6A, absolute stoichiometry, chemical deamination) | Liu C et al. 2023 *Nat Biotechnol* 41:355–366, [doi:10.1038/s41587-022-01487-9](https://doi.org/10.1038/s41587-022-01487-9) | GEO [GSE210563](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE210563). Per-sample site tables `GSM*_35bp_m2.totalm6A.FDR.csv.gz` (e.g. `GSM6432590_293T-mRNA-1_...`, 8.0 MB), files dated 2022-08-04 (GEO `suppl/filelist.txt`) | L2 curated (called sites with stoichiometry; sequences, negatives and splits must be built) |
| C | **m6A-Atlas v2.0** (aggregated high-resolution m6A sites, 13 technologies) | Liang Z et al. 2024 *NAR* 52:D194–D202, [doi:10.1093/nar/gkad691](https://doi.org/10.1093/nar/gkad691) | http://rnamd.org/m6a/download_high.php → `download/high/hg38/hg38_CL_Tech.txt.gz` (20.2 MB, Last-Modified 2022-12-16); files for mm10, TAIR10, BDGP6, Rnor6, R64-1-1, danRer10 too | L2 curated (positives only, with a 101-nt `SeqCont`) |
| D | **m6A-SAC-seq** (m6A, stoichiometry, enzyme-assisted allyl labeling) | Hu L et al. 2022 *Nat Biotechnol* 40:1210–1219, [doi:10.1038/s41587-022-01243-z](https://doi.org/10.1038/s41587-022-01243-z) | GEO [GSE162357](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162357): supplementary files are only HSC shRNA control/M3-14-KO `.tsv.gz` (4 files, ~7 MB each). TODO: locate the HeLa/HEK293/HepG2 site tables (likely paper supplementary data). Its sites are also in m6A-Atlas (104,559 hg38 rows tagged m6A-SAC-seq). | L2 curated |
| E | **BID-seq** (pseudouridine, stoichiometry) | Dai Q et al. 2023 *Nat Biotechnol* 41:344–354, [doi:10.1038/s41587-022-01505-w](https://doi.org/10.1038/s41587-022-01505-w) | TODO: GEO accession for the HeLa/HEK293T/A549 mRNA site tables (a search snippet mentions GSE179798; unverified). Pipeline: https://github.com/y9c/pseudoU-BIDseq (from the BID-seq protocol, [doi:10.1038/s41596-023-00917-5](https://doi.org/10.1038/s41596-023-00917-5)) | L2 curated |

## Input

| # | Sequence | Alphabet | Length | Species / cells |
|---|---|---|---|---|
| A | Window centred on the candidate nucleotide (index 50, 0-based); the centre base always matches the modification's base (checked for all 12 labels) | **DNA letters `A/C/G/T`**, no N in the files | 101 nt, fixed | Human. The MultiRM sources are GEO sets from multiple cell lines plus RMBase and RADAR (PMC8242015) |
| B | Genomic coordinate + strand + gene/transcript. **No sequence in the file**: extract windows from the genome | — | chosen by us | Human (HEK293T, HeLa, siRNA/stress conditions) and mouse (MEF); GEO lists *Homo sapiens* and *Mus musculus*. TODO: genome build (hg38?) from the GEO sample processing notes |
| C | `SeqCont` column, a 101-nt genomic window (DNA letters, `T`) | ACGT | 101 nt | Human (hg38 file: 427,760 sites) plus 6 other genomes; cell line per site in `Cell_Line` |
| D | Coordinates (TODO: confirm columns) | — | chosen by us | Human cell lines, HSPC differentiation |
| E | Coordinates | — | chosen by us | Human cell lines, 12 mouse tissues (PubMed abstract) |

## Label

| # | Label and derivation |
|---|---|
| A | `label` = space-separated 12-dim binary vector. Column order is not documented in the CSV; it matches the MultiRM `train_out` order `Am, Cm, Gm, Um(Tm), m1A, m5C, m5U, m6A, m6Am, m7G, Psi, AtoI`, which is consistent with the centre base of the positives. TODO: confirm with the BEACON loader code. Train: 304,661 rows, of which 152,208 are all-zero negatives and 5 carry more than one label. Val: 3,599 rows, 150 positives per label + 1,799 negatives. Test: 1,200 rows, 50 positives per label + 600 negatives. Negatives are "randomly selected from the unmodified bases of the same transcript containing the positive sites"; for m6A and m6Am "the motif was used to further restrict the positive and negative data" (PMC8242015). |
| B | Per site: `Ratio` and `NormeRatio` (m6A fraction, 0–1; mean 0.42 in the HEK293T rep1 file), `AGcov`, `Acov`, `Pvalue`, `P_adjust`, `NonCR` (non-conversion rate). The HEK293T rep1 file has 214,715 rows. TODO: how many pass the paper's replicate/FDR criteria; the paper's final site count is not verified here. The file holds positives only. Unmethylated A's with coverage are not listed, so true negatives need the raw data or a proxy. |
| C | Presence (positives only). `Technique`, `Cell_Line` and `GSE_tech_species_cellLine_treatment` per site. 336,906 of 427,760 hg38 sites are supported by a single technique. The miCLIP-derived sites are antibody-based. |
| D | m6A stoichiometry per site (paper: ~10,000 sites per cell line in HeLa, HEK293 and HepG2, per the Nature article summary). TODO: verify the column names. |
| E | Ψ fraction (deletion ratio). Only 575, 543 and 922 sites with fraction >10% in HeLa, HEK293T and A549 (from a PMC10017504 search snippet; TODO: verify in the paper) |

## Task type
- **A:** upstream it is **Multi-label classification** (12 labels; BEACON's table says "Multi-label Cls", its text says "categorical label y ∈ {0..11}"). Recommended framing for our QC tool: split it into **Binary classification** per modification. Use positives of type X against negatives with the same centre base, e.g. m6A (n = 64,978 train positives) vs. A-centred negatives. That gives a scalar label per row.
- **B:** **Regression** on `Ratio` among called sites (recommended: avoids defining negatives, and one scalar per row). Alternatively **Binary classification** of site vs. matched unmethylated DRACH A.
- **C/D:** Binary classification with constructed negatives. D could also be regression on stoichiometry.
- **E:** too small for a starter.

None of these needs per-position labels if we keep the window-centred framing. A transcript-level token classification framing (Multi-label classification, nucleotide-level) is possible later but is not recommended now.

## Splits
- **A:** upstream train/val/test is fixed; val and test are balanced and tiny (50 positives per label in test). **Leakage:** 23 of 1,200 test sequences and 32 of 3,599 val sequences also occur verbatim in train; train has 490 duplicate sequences (our check). Windows from the same transcript can overlap. Recommendation: re-split by gene or chromosome and deduplicate overlapping windows.
- **B–E:** no upstream split. Split by chromosome (e.g. hold out chr1/chr8) or by gene. Stratify by cell line or condition, or hold out whole conditions.
- Nearby sites in one transcript share context, and m6A sites cluster (the GLORI abstract notes "clustered m6A modifications"). Hold out whole genes.

## Metric
- A: upstream AUC (BEACON reports RNA-FM 94.98, LSTM 94.83, MultiRM "literature SOTA" 84; BEACON Table 3). MultiRM reports AUCb (vs. matched negatives) and AUCm (vs. other labels), plus MCC (PMC8242015).
- B/D: Spearman/Pearson on stoichiometry.
- Classification framings: AUROC and AUPRC.

## Known confounders
- **A, measured on the BEACON test split:** a logistic regression on 7 trivial features gets **mean AUROC 0.92** across the 12 labels (range 0.84 Am to 0.98 m6A). The features are one-hot centre base, DRACH at the centre, global GC and ±10-nt GC. That is close to the pretrained RNA LMs (~0.95). Specifics:
  - **The centre base nearly determines the label family.**
  - **Motif-defined positives:** 100% of m6A positives have DRACH at the centre, vs. 50% (train) / 22% (test) of A-centred negatives.
  - **GC shift:** mean GC 0.41 (positives) vs. 0.48 (negatives) in train; 0.44 vs. 0.53 in test.
  - Our AUROC computation may differ from BEACON's aggregation, so the comparison is approximate.
- **Detection method bias:**
  - m6A-Atlas hg38 is dominated by miCLIP (240,396 sites; antibody crosslinking biases).
  - MAZTER-seq (45,721) and m6A-REF-seq (26,256) are restricted to ACA motifs by the MazF enzyme, so the "positives" inherit that motif.
  - GLORI and m6A-SAC-seq are antibody-free, but coverage-limited.
- **Expression / coverage:** called sites are only in well-expressed transcripts (GLORI `Genecov`, `AGcov`), so negatives drawn from unexpressed regions differ in transcript type and GC.
- **Cell line and condition:** a site's presence depends on the cell line, and multi-source sets (A, C) mix cell lines. The source dataset may be decodable from sequence (different gene sets).
- **Transcript position:** m6A is enriched near stop codons and in 3′ UTRs. A window's region type (CDS vs. 3′ UTR), which is detectable from codon periodicity, can predict the label.
- **Alphabet:** A and C are genomic DNA letters (T). RNA FMs that expect U need adapter conversion, which is allowed only in model adapters per project rules.

## License

| # | License | Where read |
|---|---|---|
| A | BEACON repo Apache-2.0 (GitHub API for terry-r123/RNABenchmark). BEACON's own asset table lists MultiRM as "MIT" (arXiv:2406.10391 Table 22). The MultiRM repo is MIT (GitHub API); its Zenodo record 4851898 is "other-open". The underlying data are from GEO, RMBase and RADAR (PMC8242015). RMBase/RADAR terms: TODO. | as listed |
| B | GEO: "NCBI places no restrictions on the use or distribution of the GEO data", though submitters may claim IP (https://ncbi.nlm.nih.gov/geo/info/disclaimer.html, via search snippet; the page itself was CAPTCHA-blocked). No explicit data license from the authors. TODO: check the GLORI paper's data availability section. | GEO |
| C | **Not stated.** The site footer reads "Copyright © 2022. The Chen Lab. All Rights Reserved" (http://rnamd.org/m6a/, `help.php`). We found no license on the download page. Treat as recipe-only until clarified. | rnamd.org |
| D | GEO (as B) for the deposited HSC files; paper supplementary tables: TODO | GEO |
| E | TODO (GEO accession unverified) | — |

## Triage notes
- Size:
  - A: 38.4 MB train.csv, 0.45 MB val, 0.15 MB test.
  - B: 125 MB GEO tar with ~60 files; per-sample site tables are 1–8 MB gzipped.
  - C: 20.2 MB (hg38).
- Format:
  - A: CSV (`sequence,label`).
  - B: tab-separated `.csv.gz`.
  - C: TSV `.txt.gz` or `.rds`.
  - D: TSV.
- Effort:
  - **A: easy.** Download from Google Drive, split the labels into per-modification binary tasks, re-split by deduplicated sequence. It is a strong QC showcase because trivial features nearly solve it.
  - **B: medium.** It needs genome window extraction (genome build TODO), replicate merging and a coverage filter. The regression framing avoids the negative-definition problem.
  - **C: medium.** It needs a negative-construction policy, and the license is unclear.
  - **D and E: painful for now.** The site tables aren't located and E is small.
- Recommendation:
  1. **Start with A (BEACON Modif), m6A slice as Binary classification.** Keep the upstream split for comparability, and add a gene-level re-split. Its main value is diagnostic: it documents motif/base/GC decodability of the label.
  2. **Add B (GLORI HEK293T) as Regression on m6A fraction among sites**, e.g. requiring coverage ≥ TODO and both replicates. This asks whether FMs predict stoichiometry beyond DRACH, with a motif-matched baseline. HeLa and HEK293T give a cross-cell-line test.
- Open questions:
  - Confirm the BEACON label column order.
  - Where is MultiRM's original `data_12RM.h5`, and what are RMBase and RADAR's license terms?
  - GLORI: genome build, the replicate/FDR criteria used in the paper, and whether the authors state a data license.
  - For classification framings, what is the negative policy: same-motif unmethylated sites with coverage, or any same-base site?
  - Should the m6A-Atlas license be clarified with the Chen/Meng labs before any use beyond a recipe?
