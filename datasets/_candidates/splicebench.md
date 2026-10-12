# SpliceBench (Smith & Kitzman 2023 splice-variant benchmark, "splicebench2023")

Predict whether a single-nucleotide variant disrupts splicing (splice-disruptive vs neutral) from the reference and alternative sequence around an exon.

**Status:** candidate. Binary classification over ref/alt variant pairs; does not fit as-is (needs the ref/alt variant extension, or a zero-shot delta-score protocol).

**Name check:** We found no paper or preprint titled "SpliceBench", and no GitHub, Zenodo or Hugging Face resource with that exact name (searched September 2026). The closest match is the Kitzman lab repository `kitzmanlab/splicebench2023` (https://github.com/kitzmanlab/splicebench2023), whose Zenodo data file is named `splicebench_data.tar.gz`. This card describes that resource. Other things with similar names or topics: `bluhm/splicebench` is an unrelated socket-splice benchmarking tool (https://github.com/bluhm/splicebench). He & Florea 2026, "Benchmarking foundation models for splice site and exon annotation" (bioRxiv, https://doi.org/10.64898/2026.02.22.707219), is a GENCODE/MANE per-nucleotide benchmark that the paper does not name (https://pmc.ncbi.nlm.nih.gov/articles/PMC13160154/). TODO: confirm with whoever proposed "SpliceBench" which resource they meant.

## Biological question
Can a model tell which point mutations in and around an exon change its splicing? That requires knowing the core splice-site motifs and also the exonic and intronic splicing enhancers/silencers, how strong the splice sites of the exon are, and its baseline inclusion. The benchmark was designed to test exactly the variants outside the essential GT/AG dinucleotides, where predictors disagree (paper abstract: https://pmc.ncbi.nlm.nih.gov/articles/PMC10734170/).

## Source
- Publication: Smith C, Kitzman JO. "Benchmarking splice variant prediction algorithms using massively parallel splicing assays", Genome Biology 2023, https://doi.org/10.1186/s13059-023-03144-z (bioRxiv https://doi.org/10.1101/2023.05.04.539398).
- Data: Zenodo https://doi.org/10.5281/zenodo.8351873 and https://doi.org/10.5281/zenodo.8351879, both dated 2023-09-16. Each record holds `splicebench_data.tar.gz` (334,223,475 bytes), `splicebench2023-main.zip` and `splfxseq-master.zip` (file sizes from the Zenodo API). Code: https://github.com/kitzmanlab/splicebench2023.
- Processing level: L3 task-ready. Per-variant tables already carry a binary SDV/neutral call per variant and the eight tools' scores (checked in the downloaded `for_zenodo/scored_data/*.txt`). We only need to add sequence windows.

## Input
- Each row is one SNV given by `chrom`, `hg19_pos`, `ref`, `alt` (ref and alt are always 1 nt; checked in the files). No sequence is included: we would extract ref and alt windows from hg19 (MLH1 also has `hg38_pos`). Alphabet is DNA from the genome FASTA, so T→U goes in the adapter. N is unlikely in these regions (TODO: confirm).
- Region: "restricted to internal coding exons ±100 bp". Variants lie in the target exon or within 100 bp of it (https://pmc.ncbi.nlm.nih.gov/articles/PMC10734170/).
- Targets (files in `for_zenodo/scored_data/`, rows counted from the downloaded files): POU1F1 exon 2 (941), MST1R/RON exon 11 (598), FAS exon 6 (189), WT1 exon 9 (502), BRCA1 SGE (1,386), MLH1 clinical (296). The paper states "2230 variants from four MPSA studies", "1386 variants in BRCA1" (SGE; only intronic or synonymous variants kept) and "296 variants in ... MLH1", and these counts match (https://pmc.ncbi.nlm.nih.gov/articles/PMC10734170/). Species: human.
- Caveat: the MPSA measurements come from minigenes, whose flanking context (vector, truncated introns) differs from the genome. Windows from hg19 will not exactly match the assayed sequence. TODO: check whether the minigene sequences are in the source studies' supplements.
- Upstream sources: MST1R (Braun et al. 2018, Nat Commun, doi:10.1038/s41467-018-05748-7), FAS (Julien et al. 2016, Nat Commun, doi:10.1038/ncomms11558), POU1F1 (Gergics et al. 2021, AJHG, doi:10.1016/j.ajhg.2021.06.013), WT1 (Smith et al., "High-Throughput Splicing Assays…", ref. 58; TODO: full citation), BRCA1 (Findlay et al. 2018, Nature, doi:10.1038/s41586-018-0461-z). MLH1 was curated from 77 publications (1995–2021). All from the reference list and methods of https://pmc.ncbi.nlm.nih.gov/articles/PMC10734170/.

## Label
- Binary: splice-disruptive variant (SDV) vs neutral, taken from each source study's own calls. Intermediate variants (n=121) were removed. For MST1R, SDV means "≥5% change in isoform frequency from WT minigenes at an FDR-corrected p<.05". For FAS, SDV is Category "S" (skipping) or "we" (inclusion). For MLH1, calls come from RT-PCR/minigene evidence in the literature (https://pmc.ncbi.nlm.nih.gov/articles/PMC10734170/). The definitions differ per dataset, so the label is not uniform.
- Continuous effect sizes are also present, in different units per dataset: FAS enrichment scores; POU1F1/WT1/MST1R per-isoform z-scores or PSI-type values; BRCA1 RNA and function scores (same source; columns seen in the files).
- Class balance: the paper reports 1,060 SDV vs 2,852 neutral. The per-file `sdv_fc2`/`sdv` columns give BRCA1 223/1163, FAS 115/74, MLH1 160/136, POU1F1 96/845, MST1R 409/189 and WT1 57/445 (SDV/neutral), which sums to 1,060/2,852 (counted from the files). The SDV fraction ranges from 10.2% (POU1F1) to 68.4% (MST1R) per exon (paper).

## Task type
**Binary classification** on variant pairs (ref vs alt window). The label could also be framed as **Regression** of the per-dataset effect score, but the units differ across datasets, so that would only work within one dataset. It needs the **ref/alt variant-pair** schema extension (or a separate zero-shot protocol: score = model delta between ref and alt, with no training). With only 6 loci, it is best as a **zero-shot / evaluation-only** set (compute an embedding or likelihood delta, then AUPRC) rather than for fine-tuning. Recommended: binary, evaluation-only, per-variant ref/alt, with results reported per gene.

## Splits
- Upstream: none. It is a pure benchmark, and the tools were used pre-trained.
- Recommendation: use it as a test-only set. If probes are trained, use leave-one-gene(exon)-out cross-validation. A random split leaks heavily because all variants of one exon share nearly the same window (saturation mutagenesis: neighbouring variants differ by 1 nt). Check overlap with the pretraining and fine-tuning data of any splice model (these genes are in GENCODE, so they are in SpliceAI-style training sets).

## Metric
- Upstream: prAUC (AUPRC) per classifier and gene as the main metric; also Pearson r between predicted and measured effects, "transcriptome-normalized sensitivity" (threshold set so that a fixed fraction, e.g. 10%, of a 500k random background variant set is called SDV), and Youden's J (https://pmc.ncbi.nlm.nih.gov/articles/PMC10734170/).
- Recommended: AUPRC per gene plus the pooled value. The class balance differs a lot per exon, so pooled numbers alone are misleading. Add Spearman correlation within each dataset against the continuous effect score.

## Known confounders
- **Position / variant category**: the essential GT/AG dinucleotide positions are almost always SDV. Distance to the splice site (the paper's categories: essential dinucleotide, intron 3–10 bp, intron 11–100 bp, exon <10 bp, deep exon ≥10 bp) predicts much of the label. Report results by region and compare against a position-only baseline.
- **Per-exon base rates**: SDV rate ranges from 10.2% to 68.4% by exon, so exon identity is a strong confounder in pooled metrics. Exons with intermediate baseline inclusion (FAS ex6, MST1R ex11) are harder.
- **Heterogeneous label definitions and assays**: different thresholds per study; minigene (HEK293T for MST1R) vs endogenous SGE (BRCA1) vs literature curation (MLH1). The MLH1 set comes from clinical literature and is enriched for canonical-site variants (the paper says clinical sets are "strongly enriched for canonical splice site mutations").
- **Selection in BRCA1**: missense/nonsense variants were excluded (only intronic/synonymous kept). POU1F1 includes missense, synonymous and nonsense (`var_type` column).
- **Isoform choice**: POU1F1 (alpha/beta) and WT1 (KTS+/KTS−) have alternative isoforms. The label depends on which isoform ratio counts as disruption (discussed in the paper).
- **Near-duplicate inputs**: all variants of one exon have nearly the same ref window, so embedding models can shortcut via locus identity.

## License
- The paper states "All code and data are provided under an MIT license" (https://pmc.ncbi.nlm.nih.gov/articles/PMC10734170/). The Zenodo records disagree: 8351879 is labelled `mit-license` and 8351873 `cc-by-4.0` (Zenodo API metadata). The GitHub repo has an MIT LICENSE (GitHub API). Redistribution looks allowed.
- The underlying measurements come from third-party supplements (Nat Commun, AJHG, Nature). TODO: check that the source supplements allow redistribution. The Nat Commun papers are presumably CC-BY but this was not verified. BRCA1 Findlay 2018 (Nature) supplementary terms are unverified.

## Triage notes
- Size: 3,912 variants in 6 tables. The archive is 334 MB compressed (most of it a GTEx table of about 1.1 GB and a 375 MB random 500k background set, which we don't need). The six scored tables are 0.2–5 MB each (checked in the downloaded archive).
- Format: tab-separated `.txt` with many columns (135–972 per file), plus GENCODE GTFs (v26; v38lift37 MANE Select).
- Effort: medium. Labels are ready, but we need an hg19 window-extraction recipe, a harmonised label column across 6 files with different schemas, ref/alt pair support, and a decision on minigene vs genome context.
- Open questions:
  - Is this the "SpliceBench" that was meant? (See the name check above.)
  - Evaluation-only (zero-shot delta) or probe with leave-one-gene-out?
  - Include MLH1 (clinical literature, different evidence type) or keep MPSA+SGE only (3,616 variants)?
  - Window length and centring (variant-centred vs exon-centred) for short-context RNA FMs.
  - The 500k random background set could give a "fraction of background called SDV" calibration, as in the paper.
