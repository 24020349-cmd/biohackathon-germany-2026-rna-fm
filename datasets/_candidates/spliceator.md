# Spliceator

Predict whether a fixed-length genomic window has a real splice donor (or, in a separate task, acceptor) at its centre, from the window sequence, across >100 eukaryotic species.

**Status:** candidate. Binary classification (two separate tasks: donor, acceptor); fits the current QC tool as-is.

## Biological question
Can a model separate real donor/acceptor sites from non-sites across very different eukaryotes (primates to protists)? That needs the conserved and lineage-specific parts of the splice-site consensus and exon/intron context around it. The hardest negatives are GT or AG dinucleotides that are not splice sites, so the model has to learn more than the dinucleotide.

## Source
- Publication: Scalzitti N, Kress A, Orhand R, et al. "Spliceator: multi-species splice site prediction using convolutional neural networks", BMC Bioinformatics 22, 561 (2021), https://doi.org/10.1186/s12859-021-04471-3. Positives come from the G3PO+ gene set, which extends G3PO (Scalzitti et al. 2020, BMC Genomics, https://doi.org/10.1186/s12864-020-6707-9).
- Data: `data.tar.gz` from the download page https://bigest-icube.fr/spliceator/download (www.lbgi.fr/spliceator redirects there). The file link is https://bigest-icube.fr/spliceator/static/data/data.tar.gz: 494,631,258 bytes gzip, server Last-Modified 2026-03-15, but the archive contents are dated 2021-05/06 and the gzip header says 2021-06-15 (checked by download). Note: the server sends it with `Content-Encoding: gzip` and truncates plain downloads. Use `curl -H "Accept-Encoding: gzip"` to get the raw file. The GitLab repository named in the paper (https://git.unistra.fr/nscalzitti/spliceator) now redirects to a login page (checked September 2026).
- Processing level: L3 task-ready. It ships ready train/test CSVs (sequence, label) per site type, window length and negative design.

## Input
- A genomic DNA window centred on the candidate site. The paper says "each sequence is of length 600 nt with the GT (donor) or AG (acceptor) dinucleotide in the central position (301 and 302)". Shorter versions (20, 80, 140, 200, 400 nt) are cut around the same centre, and the paper's final models use 200 nt (https://pmc.ncbi.nlm.nih.gov/articles/PMC8609763/). In the files, positives have GT (donor) or AG (acceptor) at 0-based offset L/2 (checked on GS_1, L=200 and 600).
- Alphabet: A/C/G/T, uppercase DNA. No N: the paper says N-containing positives were excluded, and none were found in the GS_1 files we checked. T→U belongs in the adapter.
- Species: positives from 114 (donor) and 112 (acceptor) UniProt species codes. The most common are HUMAN (648 donor), BOVIN, MOUSE, CHLSB and RAT (counted from `Positive/GS/POS_donor_600.csv`, whose first column is the UniProt entry name, e.g. `BBS1_HUMAN`). Training genomes and annotation: Ensembl release 87 per the paper (https://pmc.ncbi.nlm.nih.gov/articles/PMC8609763/). TODO: confirm how non-Ensembl species were handled.

## Label
- The train/test CSVs are `index;sequence;label`, semicolon-separated with no header; label 1 = splice site, 0 = non-site (checked in the files).
- Positives: the "GS" (Gold Standard) set comes from G3PO+ sequences whose gene models are "Confirmed" (error-free), with 10,973 donor and 11,179 acceptor sites. The "AS" (All Sequences) set also includes "Unconfirmed" genes and was subsampled to 12,000 each (paper; the counts match the `Positive/GS/*` files: 10,973 donor lines). Non-canonical sites are included (~2.2% of donors, ~1.3% of acceptors per paper). The files show GC donors at about 1.2%.
- Negatives come in three types: random exon windows, random intron windows, and "FP" windows (GT or AG dinucleotides that are not splice sites). Variants in the archive (`Negative/GS/*/NEG_600_*.csv`, with a `Type` column; counted):
  - GS_0: 11,000 negatives, all FP, 1:1.
  - GS_1 ("heterogeneous" 1:1): 3,700 FP, 3,650 exon, 3,650 intron.
  - GS_2: 22,000 FP, 1:2.
  - GS_10: 110,000 FP, 1:10.
  - The AS_0/1/2/10 folders follow the same scheme.
- Class balance in GS_1 donor 200 nt: train 8,644 pos / 8,788 neg; test 2,146 / 2,212 (counted).

## Task type
**Binary classification**, as two separate tasks (donor and acceptor; the paper trains separate models). It could be merged into one **Multi-class classification** (donor / acceptor / neither), but the donor and acceptor negatives were sampled separately, so keep two binary tasks. It needs nothing beyond what the QC tool already supports. Recommended: GS_0 (all-FP negatives, harder and less confounded) as the main task, with GS_1 as the "standard" comparison. Window 200 nt, with 400/600 as a context-length check.

## Splits
- Upstream: a random 80/20 train/test split of sequences within each dataset. No validation split and no split by gene, species or orthogroup (paper; the software README says "Models were trained with 80% of the data and then tested on the remaining 20%"). The 5 independent species benchmarks (human, zebrafish, fly, worm, Arabidopsis; 10,000 SS + 10,000 non-SS each) come from a different source, https://public.bmi.inf.ethz.ch/user/behr/splicing/ (directory dated 2007). They are **not** in `data.tar.gz`. The protist/plant "PVP" benchmark is also not in the archive (checked the archive listing).
- Leakage risk is high. G3PO+ is built from **orthologous genes across species**: the 10,973 GS donor positives come from only 919 UniProt entries, all orthologs of a few dozen human genes (20 BBS + 25 myopathy genes per the paper). Without grouping, the random split puts orthologous splice sites of the same exon into both train and test. In GS_1 donor, ~11% of test positives (244/2,146 at 200 nt; 295/2,150 at 600 nt) have a central 40-mer identical to a train positive (our check). Several windows from one gene also overlap each other (adjacent sites within 600 nt).
- Recommendation: re-split by orthogroup / gene family (the `Gene` column in `G3PO+.csv` links UniProt IDs to gene families), or at least by cluster (MMseqs2/CD-HIT on the windows). Optionally add a leave-clade-out split (the `Rank_1`/`Rank_2` taxonomy columns in `G3PO+.csv`) to test cross-species transfer. Use the ETH per-species sets only as external tests after checking overlap.

## Metric
- Upstream: accuracy, precision, sensitivity, specificity, F1 (https://pmc.ncbi.nlm.nih.gov/articles/PMC8609763/). Headline: 89–92% accuracy on the independent benchmarks.
- Recommended: AUROC and AUPRC per task (donor/acceptor). Also report accuracy on the FP-only negatives separately, since FP is the informative subset. AUPRC matters for GS_2/GS_10.

## Known confounders
- **Centre dinucleotide**: 97.8% of GS_1 donor positives have GT at the centre, vs 37% of negatives (only the FP third). In GS_1 about 2/3 of negatives (random exon/intron windows) lack GT/AG at the centre, so a "GT at centre" rule alone gets about 80% accuracy (our estimate from the train file counts). GS_0/GS_2/GS_10 (all-FP negatives) remove this. Use a dinucleotide-only baseline as the QC reference.
- **Exon vs intron composition**: in GS_1, random exon windows (coding composition, higher GC) and random intron windows each have their own composition, unlike boundary-straddling positives. Mean GC is similar overall (0.452 pos vs 0.437 neg at 200 nt donor; 0.436 vs 0.435 at 600 nt), but GC per window half or coding periodicity may differ. Check in QC.
- **Species composition**: positives come from the G3PO+ species mix (human, cattle, mouse, etc. dominate). TODO: check whether negatives were drawn from the same genes/species (the negative files carry `ID_uniprot`, e.g. `F1SMI2_PIG`, so this can be checked). If the species mix differs between classes, species-specific composition predicts the label.
- **Gene selection**: the gene set is narrow (BBS and myopathy genes plus orthologs), so results may not transfer to other genes.
- **Orthologs across splits** (see Splits).
- **Annotation quality as label**: "Confirmed" means the gene model matched curated protein evidence in G3PO. Alternative sites outside the chosen transcript could appear among the exon/intron negatives.

## License
- Paper: CC BY 4.0 (Crossref license metadata for 10.1186/s12859-021-04471-3; the article's licence statement).
- Software (`Spliceator_v1.0.tar.gz` from the same download page): GPL-3.0 (`LICENCE` file in the archive; README badge "License-GPLv3").
- Data archive: **not stated**. There is no licence file in `data.tar.gz` (checked the listing), and the download page says nothing about the licence. It is unclear whether the GPL of the software covers the data. The sequences are derived from Ensembl genomes/annotation (Ensembl data are generally unrestricted, but TODO: confirm for the non-Ensembl sources used in G3PO+). Redistribution: unclear, so treat as **recipe-only** (download from the upstream URL) until the authors confirm. TODO: email the authors/CSTB team about a data licence.
- ETH independent benchmarks: licence not stated on the directory listing. TODO: check for a README in the subfolders and the original publication.

## Triage notes
- Size: 494.6 MB gzip / ~1.66 GB uncompressed. It holds 4 GS + 4 AS variants × 2 site types × 6 window lengths × train/test (≈190 CSVs), plus raw `Positive/`, `Negative/` and `G3PO+.csv` (2,741 genes, with species, taxonomy, gene length, %GC and exon count). One task (GS_1, donor, 200 nt) is about 21.8k rows.
- Format: semicolon-separated CSV. The train/test files have no header (`idx;seq;label`); the raw files have headers (`ID_uniprot;Position;Extend_seq;Type`).
- Effort: easy for the as-is task (it only needs reformatting). Medium if we re-split by orthogroup, which needs joining the train/test rows back to their IDs: the train/test files have no IDs, so re-derive them from the raw `Positive`/`Negative` files, which do.
- Open questions:
  - Data licence (see above). Is it recipe-only?
  - Which negative design is the headline (GS_0 all-FP vs GS_1 mixed), and which window length (200 nt as in the paper)?
  - Re-split by orthogroup/clade? That breaks comparability with published numbers but is needed for honest QC.
  - Should the ETH per-species external sets (2007) be included as extra test sets?
  - TODO: check whether RNA-FM benchmarks (e.g. BEACON) already reuse this data and which variant/length they use, for comparability.
