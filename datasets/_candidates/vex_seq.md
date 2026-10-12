# Vex-seq

Predict the change in exon inclusion (ΔPSI) that a human genetic variant causes, from the reference and variant sequence of a short exon with its flanking introns in a splicing reporter.

**Status:** candidate. Regression on ref/alt variant pairs (ΔPSI); it needs a variant-pair representation, so it does not fit the current one-sequence-per-row QC as-is. A single-sequence PSI regression framing does fit as-is.

## Biological question
Can the model tell how a single nucleotide change (or small indel) in an exon, its splice sites or up to ~50 nt of intron shifts spliceosome recognition of an alternative exon? To solve it, a model has to know splice-site strength (5'SS/3'SS, branch point, polypyrimidine tract), exonic and intronic splicing enhancers and silencers (ESE/ESS, ISE/ISS), and how an effect depends on the exon's baseline inclusion.

## Source
- Publication: Adamson, Zhan & Graveley 2018, Genome Biology 19:71, https://doi.org/10.1186/s13059-018-1437-x
- Data:
  - Processed tables (per-replicate read counts and PSI, ΔPSI per cell line, library sequences) are in the authors' GitHub repo, last pushed 2019-04-22: https://github.com/scottiadamson/Vex-seq (`processed_files/delta_PSI_values.tsv`, `processed_files/read_counts_PSI_values.tsv`, `preprocess_data/68_97_final_sequences_fixed.tsv`).
  - GEO GSE113163 (public 17 Apr 2018) has per-replicate PSI TSVs for K562 and HepG2, plus K562 scrambled/UPF1 knockdown: https://ftp.ncbi.nlm.nih.gov/geo/series/GSE113nnn/GSE113163/suppl/filelist.txt
  - The CAGI5 HepG2 train/test files are mirrored in the MMSplice analysis repo (Apache-2.0 repo licence): https://github.com/gagneurlab/MMSplice_paper/tree/master/data/vexseq (`HepG2_delta_PSI_CAGI_training.csv`, `Vexseq_HepG2_delta_PSI_CAGI_test_true.tsv`).
- Processing level: L3 task-ready. Per-variant ΔPSI tables with hg19 coordinates, the full construct sequences and a published CAGI train/test split all exist.

## Input
- Each construct is a GRCh37 genomic fragment: at least 50 nt of upstream intron, an alternative exon of 68–97 nt, and at least 20 nt of downstream intron (paper, https://pmc.ncbi.nlm.nih.gov/articles/PMC5984807/). In the `Sequence` column of `68_97_final_sequences_fixed.tsv` the genomic part is 161–166 nt. With the constant reporter/barcode flanks (`Final Sequence`) it is 225–230 nt. We computed these lengths from the file.
- Alphabet as upstream provides it: DNA, A/C/G/T only, no N (checked in the same file).
- Organism and cells: human variants from ExAC, 2,059 variants over 110 exons (paper). They were assayed in a globin-based minigene reporter (CAGI page: https://genomeinterpretation.org/cagi5-vex-seq.html) in K562 and HepG2, in biological triplicate.
- Ref and alt: both are available as sequences. The sequence file has one row per variant with the alt applied, plus per-exon "Control Original" (reference), "Consensus" and "Mutated" splice-site control rows. By our count that is 2,389 unique constructs over 113 exon keys: 2,066 variants, 103 of them indels, and 323 controls. The CAGI files instead give only a variant spec (hg19 position, ref, alt, exon start/end), so a recipe would have to rebuild the sequences from hg19 or join them to the GitHub sequences.

## Label
- `HepG2_delta_psi` (CAGI) or `delta_psi_K` / `delta_psi_H` (GitHub `delta_PSI_values.tsv`, 2,055 variants).
- Units: ΔPSI in percentage points, from −100 to 100.
- Derivation: PSI = 100 × inclusion reads / (inclusion + exclusion reads) from RT-PCR amplicon sequencing, with UMI-collapsed reads (CAGI assessment paper, https://pmc.ncbi.nlm.nih.gov/articles/PMC6744318/). ΔPSI = PSI(variant) − PSI(reference). Barcodes with ≥15% of reads not carrying the correct variant were dropped (paper).
- Replicates: the GitHub table holds per-replicate PSI (H1–H3, K1–K3) and means (`mean_PSI_K`, `mean_PSI_H`). CAGI supplies `HepG2_ref_psi` as a covariate.
- In the full table, the K562 and HepG2 ΔPSI have Pearson r = 0.91 (our computation). The paper reports that 76.45% of variants agree in direction between the two cell lines.

## Task type
Regression, on a ref/alt pair: predict ΔPSI from (ref, alt). This is the recommended framing and the CAGI one.
- Alternatives:
  - Multi-label regression over the two cell lines (ΔPSI in K562 and HepG2).
  - Regression of absolute PSI per construct, one sequence per row. This fits the existing QC tool, but it mostly measures exon identity, since there are only about 110 reference exons.
- Beyond the current QC tool, this needs:
  - ref/alt variant pairs (a schema extension)
  - optionally two cell lines as multi-label targets
  - a grouping key (exon ID) for group-aware splitting and duplicate checks

## Splits
- Upstream CAGI5 split, by chromosome (checked in the mirrored files):
  - train: 957 variants on chr1–8, 52 exons
  - test: 1,098 variants on chr9–22 and chrX, 58 exons
  - The two sets share no exons.
- The CAGI page gives the counts as 958 and 1,099, probably counting the header line. The MMSplice paper (https://pmc.ncbi.nlm.nih.gov/articles/PMC6396468/) says 1,054 test variants in one place and 1,098 elsewhere. TODO: check which rows it dropped.
- Recommendation: keep the CAGI chromosome split. It is exon-disjoint and matches prior results. A validation split must also be grouped by exon: the median is 19 variants per exon, so random variant-level splits leak the exon's baseline PSI and sequence context.
- Leakage risk:
  - Every variant of an exon shares ~160 nt with its reference and siblings, so near-duplicate detection must be group-aware.
  - Paralogous exons across chromosomes are unchecked. TODO: run a sequence-similarity check between the train and test exons.

## Metric
- Pearson and Spearman correlation of predicted vs measured ΔPSI.
- The CAGI5 assessment also used RMSD and a 3-class (up/neutral/down) call from SD thresholds (https://pmc.ncbi.nlm.nih.gov/articles/PMC6744318/).
- MMSplice reports R = 0.68 on the test set vs 0.44 (HAL) and 0.26 (SPANR) (https://pmc.ncbi.nlm.nih.gov/articles/PMC6396468/).
- Spearman is the more robust choice because the ΔPSI distribution is heavy-tailed: in the training set the median is −0.12, the SD 14.3 and the range −88.7 to 53.9 (our computation).

## Known confounders
- **Baseline inclusion of the reference exon.** ΔPSI is bounded by [−refPSI, 100 − refPSI]. In the training set, |ΔPSI| correlates with `HepG2_ref_psi` at Spearman −0.23 (our computation), and highly included exons can only go down. A per-exon baseline (the exon's mean ΔPSI, or refPSI) may explain much of the variance. This is the key "QC-feature baseline" for this dataset.
- **Exon identity / group effects.** About 18 variants per exon in the training set, so between-exon variance can dominate within-exon variance.
- **Variant position class.** Variants in the canonical GT/AG dinucleotides have large, predictable effects, and position relative to the splice sites (`Vex-seq_positions.tsv`) is a strong shortcut. Stratify evaluation into exonic, splice-site and intronic variants.
- **Indels vs SNVs.** 103 indels in the library, 44 in the CAGI test set per MMSplice. Length change alone may be predictive.
- **Library design.** The variants are ExAC variants (common/rare population variants, not disease-enriched), in exons of 68–97 nt only, so the exon-length range is truncated. The reporter context is fixed (globin minigene), so there is no cell-type-specific genomic context.
- **Cell line.** HepG2 only in CAGI. The cell lines agree highly (r = 0.91) but not perfectly.
- **Controls.** The consensus/mutated splice-site controls must be excluded from train/test or they inflate correlations.
- **GC.** Not reported upstream. TODO: compute GC and length of ref vs alt per exon with gb-qc.

## License
- The article is CC BY 4.0, with the CC0 Public Domain Dedication waiver applying to data made available in the article (Europe PMC XML for PMC5984807: https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5984807/fullTextXML).
- The GitHub repo has no LICENSE file (the GitHub API reports none). The README says "This software is distributed under MIT License" (https://github.com/scottiadamson/Vex-seq), which covers code, not data.
- GEO (GSE113163) states no data licence.
- CAGI data are covered by the CAGI Data Use Agreement until released (http://genomeinterpretation.org/data-use-agreement.html). The full answer key has since been published: via GitHub/GEO by the data provider, and in the MMSplice repo.
- Redistribution: looks allowed for the published tables (CC BY article, public GEO, public GitHub). TODO: confirm with the Graveley lab or the CAGI organisers that the CAGI answer key counts as "released". The safe route is to build from GEO/GitHub, not from CAGI files.

## Triage notes
- Size: 2,055 variants with ΔPSI (957 train + 1,098 test in CAGI) and 2,389 constructs in total. Files are under 4 MB.
- Format: TSV/CSV on GitHub, gzipped TSV on GEO.
- Effort: easy to medium. The labels and sequences are ready. The work is joining ΔPSI to the ref and alt sequences, dropping controls, adding an exon group ID, and the ref/alt schema extension.
- Open questions:
  - Use the CAGI HepG2 subset only, or both cell lines as multi-label?
  - Which sequence window to give models: genomic only (161–166 nt) or with the reporter flanks?
  - Where does the 1,054 vs 1,098 test count come from?
  - Does gb-qc need a ref/alt "delta" mode before this dataset can be accepted?
