# RNAcompete (Ray et al. 2013)

Predict the in vitro binding intensity of a purified RNA-binding protein (RBP) to a short synthetic RNA probe, from the probe sequence.

**Status:** candidate. Regression, one dataset per RBP experiment; nearly task-ready (one probe x experiment intensity matrix with a built-in Set A / Set B split).

## Biological question
A model that solves this has to know each RBP's intrinsic sequence specificity (k-mer and motif preferences, spacing, a little of the local structure) without cellular context: no transcript expression, region type or competition. It isolates what "binding preference" a model learned from sequence alone, so it's a clean contrast to in vivo eCLIP.

## Source
- Publication: Ray et al. 2013, "A compendium of RNA-binding motifs for decoding gene regulation", Nature 499:172–177, [10.1038/nature12311](https://doi.org/10.1038/nature12311) (checked on PubMed, PMID 23846655).
- Data: Hughes lab supplementary page, https://hugheslab.ccbr.utoronto.ca/supplementary-data/RNAcompete_eukarya/ . Files (HTTP Last-Modified): `norm_data.txt.gz` (249,998,462 B, 2013-04-02), `raw_data.txt.gz` (95,489,379 B, 2013-10-10), `z_scores.txt.gz` (100,628,394 B, 2013-04-02; 7-mer Z-scores), `e_scores.txt.gz`, `RBD_v3_design_unified.txt` (47,537,452 B; array design), `SupplementaryData1_RNAcompete_master_file.xlsx` (experiment metadata), motif files, and `rnacompete_normalization_scripts.tar.gz` (MATLAB). The paper also cites GEO GSE41235 for raw and processed microarray data (https://pmc.ncbi.nlm.nih.gov/articles/PMC3929597/; the GEO page itself was behind a CAPTCHA, TODO: check what GSE41235 contains).
- Processing level: L3 task-ready — `norm_data.txt.gz` is already one row per probe, one column per experiment, with the probe sequence and Set A/B label.

## Input
One synthetic RNA probe per row. In `norm_data.txt.gz` (columns `Probe_Set`, `RNA_Seq`, `Probe_ID`, then one column per experiment) sequences are given in **U** alphabet with only A/C/G/U (no N), lengths 30–41 nt (counts: 38 nt 140,089; 35 nt 62,011; 30 nt 35,866; 39 nt 2,951; 41 nt 436; a handful at 33/34/36). The paper describes about 240,000 RNAs of 30–41 nt covering every 9-mer at least 16 times; each half (Set A / Set B) contains at least 8 copies of every 9-mer, 33 of every 8-mer and 155 of every 7-mer (https://pmc.ncbi.nlm.nih.gov/articles/PMC3929597/). Species: none (synthetic probes); the proteins are GST-tagged RBD constructs from 24 eukaryotes (85 human, 61 Drosophila, 61 from 18 other eukaryotes, per the paper). TODO: check whether the probe sequence in the file includes the constant flanks used for pool synthesis.

## Label
Normalized probe intensity per experiment (continuous; for RNCMPT00100: min -2.64, median 0.0, max 188.6, so heavily right-skewed, which suggests a background-subtracted, median-centred scale). Measured by a single pull-down of the GST-RBP with the RNA pool, then labelling and hybridization of the bound RNA to a microarray (the design file uses Agilent-style control IDs such as `GE_BrightCorner`; TODO: confirm the platform). The exact normalization is in the MATLAB scripts (TODO: read `rnacompete_normalization_scripts.tar.gz` and state the unit). 244 experiment columns (`RNCMPT00001`-style IDs) in `norm_data.txt.gz`. The paper reports 207 RBPs from 193 unique genes, while the abstract says 205 distinct genes; the column count is higher because some proteins have several experiments or constructs (TODO: map columns to proteins using the master xlsx). Missing values: 1.3% of all cells are NaN; median 240 NaN per experiment, but 8 experiments have more than 10% NaN (max 107,121), which suggests they were run on one half only or failed QC (TODO: check).

## Task type
Regression (recommended): one dataset per experiment, one probe per row, label = normalized intensity. The QC tool handles it as-is. Alternatives: Multi-label regression (all 244 experiments as columns on the shared probe set), which is natural since every experiment uses the same probes, but it needs multi-target support and NaN handling. Binary classification (top-k probes vs the rest, as some papers threshold) loses information; avoid it. Many downstream papers evaluate on 7-mer E/Z-scores rather than probes; that's an evaluation choice, not a separate dataset.

## Splits
Upstream split: `Probe_Set` = SetA (120,326 probes) / SetB (121,031 probes), total 241,357. The two halves were designed as independent pools with similar k-mer coverage, and the standard protocol (DeepBind, Alipanahi et al. 2015, [10.1038/nbt.3300](https://doi.org/10.1038/nbt.3300); described in cDeepbind, https://www.biorxiv.org/content/10.1101/345140v1.full) trains on Set A and tests on Set B. Recommendation: keep that as the test split and carve validation out of Set A. Leakage and QC notes:
- **Exact duplicate sequences within a set**: 21,367 sequences appear twice with different `Probe_ID`s (10,684 pairs in Set A, 10,683 in Set B), for example `RBD_v3_000001` and `RBD_v3_114782`. None is shared across the sets. They look like replicate spots with separate intensities; a random split within Set A would leak, so dedupe (average) or group them.
- Set A and Set B share all short k-mers by design, so "novel k-mer" generalization is never tested; the split tests generalization to new contexts of known k-mers.
- Near-duplicate probes (sharing long substrings) have to be checked by the QC tool; the design covers each 9-mer 8 or more times per set.

## Metric
Pearson and Spearman correlation between predicted and measured intensities on Set B (DeepBind's main metric was Pearson on Set B). Because the intensity is heavily skewed, Spearman is more robust, and AUROC on the top probes (as in DeepBind's evaluation) is a useful secondary metric. Upstream (the paper) mainly reports 7-mer E/Z-score concordance between Set A and Set B, not probe-level prediction.

## Known confounders
- Probe design is synthetic and short (30–41 nt), so no transcript context; models pretrained on transcripts see an out-of-distribution input.
- Probe length has three main groups (30/35/38 nt); if intensity correlates with length (more k-mers per probe), a length-only baseline could have some signal. Check.
- GC and U content: many RBPs prefer U- or GU-rich sequence, and intensity may also correlate with overall G content through array hybridization or secondary structure, independent of the RBP. A composition-only baseline should be run for every experiment.
- Probe secondary structure: the pool was designed to cover k-mers, and structured probes can block binding sites (TODO: check whether the design constrained structure).
- Array batch and spatial effects (the design file has array rows/columns), which the normalization is meant to remove.
- Non-specific "sticky" probes that come up high in many experiments regardless of RBP. Check the correlation of each probe's rank across experiments.

## License
Not stated. We looked at the Hughes lab supplementary page (https://hugheslab.ccbr.utoronto.ca/supplementary-data/RNAcompete_eukarya/): it has no license or terms-of-use text. The GEO copy (GSE41235) falls under the NCBI GEO disclaimer: "NCBI places no restrictions on the use or distribution of the GEO data", but submitters may claim IP rights (https://ncbi.nlm.nih.gov/geo/info/disclaimer.html, via search snippet; the page itself was not fetched). Redistribution looks acceptable for the GEO copy but isn't explicitly licensed; consider recipe-only, or ask the Hughes lab (TODO).

## Triage notes
- Size: 241,357 probes x 244 experiments in one matrix (`norm_data.txt.gz`, 250 MB gzipped).
- Format: tab-separated text (gzipped); design in a tab-separated array layout; metadata in xlsx.
- Effort: easy — one file, the split is given, and sequences are already in RNA alphabet. The main work is mapping experiment IDs to proteins, choosing a subset of RBPs and handling the duplicate probes and NaN.
- Open questions:
  - Which experiments to include (human only? one per protein? drop the 8 NaN-heavy ones?).
  - Label unit and normalization (read the MATLAB scripts); whether to log-transform or clip the long right tail.
  - How to handle the 21,367 duplicated sequences (average vs keep both in the same split).
  - License: ask the Hughes lab, or take the GEO copy.
  - Whether newer RNAcompete data (later Hughes lab releases, e.g. for additional RBPs) should be added (TODO: check).
