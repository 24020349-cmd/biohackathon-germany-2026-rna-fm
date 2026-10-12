# ENCODE eCLIP

Predict whether an RNA-binding protein (RBP) binds a transcript window in vivo (K562 or HepG2 cells), from the window's sequence.

**Status:** candidate. Binary classification, one dataset per RBP x cell line; not task-ready upstream (only peaks are provided, so we must choose windows and negatives ourselves).

## Biological question
A model that solves this has to know the RBP's sequence preference (motif, often degenerate or low-complexity) plus the context it binds in vivo: region type (intron, 3' UTR, CDS), local structure and accessibility, and co-binding. Because negatives have to be built by us, the task also tests whether a model beats simple biases in CLIP data (crosslinking preference for U-rich sequence, expression of the host transcript), which is exactly what the diagnostic framework is meant to measure.

## Source
- Publication: eCLIP method and first 102 experiments / 73 RBPs: Van Nostrand et al. 2016, Nat Methods, [10.1038/nmeth.3810](https://doi.org/10.1038/nmeth.3810). ENCODE III RBP map: Van Nostrand et al. 2020, Nature, [10.1038/s41586-020-2077-3](https://doi.org/10.1038/s41586-020-2077-3) (both checked on PubMed).
- Data: ENCODE portal, eCLIP experiments: https://www.encodeproject.org/search/?type=Experiment&assay_title=eCLIP&status=released . Queried via the portal JSON API on 2026-09-25: 252 released experiments (145 K562, 105 HepG2, 2 adrenal gland), 168 distinct targets, released 2015-07-15 to 2023-02-03; 225 have both hg19 and GRCh38 files, 27 GRCh38 only. The two adrenal-gland experiments and any ENCODE4 additions beyond the 2020 paper's set need checking (TODO: list which experiments are post-2020).
- Processing level: L2 curated — ENCODE provides reproducible (IDR-merged) peak calls per experiment, but no windows, negatives or splits.

## Input
Genomic sequence under or around a peak, extracted from GRCh38 on the peak's strand (so upstream alphabet is DNA: A/C/G/T, with N possible in rare assembly gaps; conversion to U is a model-adapter concern). Peaks are narrow: in the RBFOX2 K562 merged file (ENCFF206RIM) widths are 2–265 nt, median 70 nt, so a fixed window centred on the peak or on its 5' end (the crosslink site) is needed. Published derivatives use 101 nt (Horlacher et al. 2023), 150 nt (DeepRiPe) or 300 nt (RBPNet). Species: human; cell lines K562 and HepG2. The merged files include some peaks on non-canonical contigs (e.g. one on `chr14_GL000194v1_random` for RBFOX2), which should be dropped.

## Label
Binary bound / unbound per RBP. Positives: IDR-reproducible peaks. In the GRCh38 "merge peaks" bed narrowPeak files the name column is `<RBP>_<cell>_IDR`, column 7 holds a log2 fold-enrichment over the size-matched input (SMInput) and column 8 a -log10 p-value (observed in ENCFF206RIM; TODO: confirm the column semantics against the ENCODE eCLIP pipeline documentation). Negatives are not provided and must be sampled (see options below). Size: 252 experiments, about 150 RBPs in the 2020 set (Horlacher et al. 2023 count 223 experiments for 150 RBPs: 103 HepG2, 120 K562; https://pmc.ncbi.nlm.nih.gov/articles/PMC10516373/). RBFOX2 K562 has 3,525 IDR peaks. Merged-peak file sizes range from 472 B to 745 KB gzipped (median about 41 KB), so peak counts per RBP vary by more than 100x (TODO: count peaks for all 252 files; it's about 21 MB to download).

### Processing-level options (open decision in TASKS.md)

| Option | What we take | Negatives | Effort |
|---|---|---|---|
| A. Raw reads / BAMs | FASTQ (972 files, about 529 GB) or GRCh38 BAMs (504 files, about 164 GB) plus SMInput; call crosslink sites ourselves (RBPNet-style: 5' read starts of R2, sliding 100-nt windows with count thresholds, then 300 nt windows; https://pmc.ncbi.nlm.nih.gov/articles/PMC10403857/) | Windows without signal, or model the input as background | painful: hundreds of GB, peak-calling choices of our own, and it becomes a count-regression task the QC tool can't handle yet |
| B. IDR-reproducible peaks from the ENCODE portal (recommended) | GRCh38 bed narrowPeak, biological_replicates [1,2], analysis step "eCLIP merge peaks step" (252 files, about 21 MB total); intersect with GENCODE transcripts, keep top N peaks by fold-change, fixed window around the 5' end | Two variants, built by the recipe: (1) random positions in transcripts that carry at least one peak of this RBP, with no peak of it ("Negative-1"); (2) peaks of other RBPs in the same cell line ("Negative-2"). Both from Horlacher et al. 2023 | medium: small downloads, a plain pybedtools/pyfaidx recipe; we pick the window length, peak cap, negative ratio and split |
| C. Existing task-ready derivative | Horlacher et al. 2023 benchmark (Brief Bioinform, [10.1093/bib/bbad307](https://doi.org/10.1093/bib/bbad307)); DeepRiPe multi-label bins (Ghanbari & Ohler 2020, [10.1101/gr.247494.118](https://doi.org/10.1101/gr.247494.118)); RBPNet windows | Given by the derivative | not easy, since no derivative ships the finished task. The Benchmark-RBP repo (MIT License, https://github.com/mhorlacher/Benchmark-RBP) commits the processed **positives** for all 223 ENCODE experiments (`data/datasets/ENCODE/processed/<RBP>_<cell>/peaks.bed` and `peaks.crosslink.bed`, plus 48 Mukherjee PAR-CLIP and 31 iONMF sets). It doesn't commit negatives or CV folds: `data/README.md` says to run a `proc/` workflow, but no `proc/` folder is in the repo tree (checked via GitHub API, 2026-09-25). Its config says `gencode.v35` while `info.json` says `v42` (TODO: which one was used). The DeepRiPe and RBPNet papers give code, not a data archive. BEACON has no RBP task (13 tasks, none CLIP; https://github.com/terry-r123/RNABenchmark). GraphProt/DeepCLIP benchmarks predate eCLIP (TODO: confirm whether DeepCLIP used any ENCODE eCLIP set) |

**Recommendation: option B**, reimplementing the Horlacher et al. 2023 protocol from its description (GENCODE-intersected replicated peaks, 5' end as crosslink site, at most 20,000 top peaks by fold-change, 1:1 negatives), and shipping **both negative sets as sibling datasets**. Build from the ENCODE files (primary source, accessions recorded), and use the Benchmark-RBP `peaks.crosslink.bed` files (MIT) only as a cross-check of our positives, not as the input. The drop in AUROC from Negative-1 to Negative-2 (mean -0.0455 to -0.0850 across binary methods in that paper) is itself a confounder diagnostic, which is the project's point. Start with a subset of RBPs (e.g. 10–20 with at least 1,000 peaks, both cell lines where available) rather than all 252.

## Task type
Binary classification (recommended): one dataset per RBP x cell line x negative scheme, one sequence per row, which the existing QC tool handles as-is. Alternatives: Multi-label classification over all RBPs on shared windows (DeepRiPe style; needs multi-label schema and QC support); Regression (nucleotide-level) of crosslink counts (RBPNet style; needs option A and per-nucleotide targets). Keep those for WP4.

## Splits
Upstream provides none. Horlacher et al. 2023 merge same-strand overlapping transcripts and split them into 5 folds (transcript-level); RBPNet splits by chromosome (validation chr2, chr9, chr16; hold-out chr1, chr8, chr15). Recommendation: split by gene or merged-transcript cluster, or by chromosome as a simpler equivalent, never by random row. Leakage risks: (1) adjacent or overlapping peaks from the same binding cluster, which put near-identical windows in train and test; (2) Negative-1 windows come from the same transcripts as positives, so a random split puts the same transcript in both; (3) the same site appears in K562 and HepG2 datasets for one RBP, and in several RBPs' datasets (Negative-2 reuses other RBPs' peaks), so cross-cell-line or multi-RBP evaluation needs a shared split; (4) paralogous genes and repeats (Alu, snoRNA hosts) give near-duplicate sequences across chromosomes, so a chromosome split isn't enough and a sequence-similarity check is needed.

## Metric
AUROC and AUPRC (Horlacher et al. 2023 also report F1). AUPRC matters if the negative ratio differs from 1:1. Report the gap between Negative-1 and Negative-2 per RBP.

## Known confounders
- Negative sampling: Negative-1 (random transcript positions) differs from peaks in region type, U content and conservation, so a model can separate them without the RBP's motif; Negative-2 cancels shared CLIP biases but may be easy for RBPs with distinct region preferences.
- Region type: many RBPs bind mostly intronic or mostly 3' UTR sites; DeepRiPe feeds region type as a separate input because it's so predictive. A region-type-only baseline should be part of the QC.
- Transcript expression: peaks are enriched in highly expressed transcripts; negatives drawn from bound transcripts partly control for this, uniform genomic negatives don't. ENCODE has transcript quantification TSVs for 54 eCLIP files (GRCh38), which isn't enough for all experiments; expression would have to come from K562/HepG2 RNA-seq (TODO: pick the ENCODE RNA-seq sets).
- UV crosslinking favours U-rich sequence; GC and U content shift between peaks and background.
- Common eCLIP artifacts (repetitive elements, snRNA/snoRNA and other abundant RNAs) described in Van Nostrand et al. 2016; peaks shared by many RBPs are probably artifacts, not binding.
- Peak width and fold-change cap: fixed windows remove length, but the choice of centre (peak middle vs 5' end) changes where the motif sits.
- Cell line and antibody/batch: K562 and HepG2 experiments come from different production batches (dates span 2015–2023).

## License
ENCODE data use policy (https://www.encodeproject.org/help/citing-encode/): "External data users may freely download, analyze and publish results based on any ENCODE data without restrictions." It asks users to cite the consortium papers and the ENCSR/ENCFF accessions. It names no explicit license (no CC-BY statement found on that page), so redistribution of derived sequences looks allowed but should be confirmed (TODO: check whether ENCODE states a formal license elsewhere, e.g. the portal's "About" or terms page). The recipe should record every ENCFF accession used.

## Triage notes
- Size: 252 experiments; 252 merged IDR peak files in GRCh38 (about 21 MB gz total); per-RBP peaks from a few hundred to tens of thousands (RBFOX2 K562: 3,525). Full raw data: about 529 GB FASTQ, about 164 GB GRCh38 BAMs (ENCODE API, 2026-09-25).
- Format: bed narrowPeak (.bed.gz) and bigBed for peaks; bigWig strand-specific signal; BAM; FASTQ. Sequences have to be extracted from GRCh38 FASTA plus a GENCODE GTF.
- Effort: medium — small downloads and standard tools, but we must decide window length, peak cap, negative scheme and split ourselves, and document them.
- Open questions:
  - Which RBPs to start with, and whether to include both cell lines per RBP.
  - Negative ratio (1:1 as Horlacher et al.) and whether to ship both negative schemes.
  - Window length (101 nt is a common choice; long-context models may want more flank) and centre (5' end vs peak middle).
  - GENCODE version to pin (Horlacher et al. used v42).
  - Whether the 27 GRCh38-only and 2 adrenal-gland experiments are in scope.
