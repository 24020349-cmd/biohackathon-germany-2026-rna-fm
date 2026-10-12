# Ribonanza (Stanford Ribonanza RNA Folding)

Per-nucleotide chemical reactivity (2A3 SHAPE and DMS) predicted from the sequence of a synthetic or natural-derived RNA construct.

**Status:** candidate. Regression (nucleotide-level), two profiles per sequence. Doesn't fit the current QC tool (scalar label per row) as-is; needs list-valued label columns in Parquet.

## Biological question
A model that solves this has to know RNA secondary (and some tertiary) structure: which nucleotides are paired, stacked or flexible in solution. It also has to know reagent chemistry: DMS reads mainly unpaired A and C, while 2A3 (SHAPE) reads backbone flexibility at all four bases. Pseudoknots are included (OpenKnot sublibraries).

## Source
- Publication: He S, Huang R, Townley J, ... Das R. "Ribonanza: deep learning of RNA structure through dual crowdsourcing." bioRxiv preprint, [doi:10.1101/2024.02.24.581671](https://doi.org/10.1101/2024.02.24.581671) (v2, 11 Jun 2024; PubMed lists it only as a preprint, PMID 38464325). TODO: check whether a peer-reviewed version has appeared since.
- Data: Kaggle competition files, https://www.kaggle.com/competitions/stanford-ribonanza-rna-folding/data (competition launched 7 Sep 2023, per https://github.com/DasLab/DataPrepRibonanzaKaggle2023). The files needed are `train_data.csv`, `test_sequences.csv` and `sample_submission.csv` (https://github.com/Shujun-He/RibonanzaNet README). There is also a pre-filtered `train_data_QUICK_START.csv` (550,743,596 bytes, seen via the third-party HF mirror https://huggingface.co/datasets/TerminatorJ/RNA_chemical_ribonanza, which is labeled "MIT" there and should not be used as the source). Per the preprint, the test-set labels and raw reads are on RMDB, SRA, Kaggle, GitHub and Google Drive, "at links provided in Supplemental Table S10" (https://www.biorxiv.org/content/10.1101/2024.02.24.581671v1.full). The Das lab Google Drive (made public at competition end) is linked from https://github.com/DasLab/DataPrepRibonanzaKaggle2023. TODO: open Table S10 and record the exact URLs and versions for the test labels (public and private LB) and for "Ribonanza+".
- Processing level: L3 task-ready. Kaggle ships per-position reactivities that are already background-subtracted and normalized, with an SN_filter flag.

## Input
- RNA sequences in the U alphabet (`A/C/G/U`), confirmed from the file header and rows of the quick-start CSV.
- Training sequences are 115–206 nt (paper). The private-leaderboard sequences are longer, 207–457 nt (PMC10925082).
- The sequences are synthetic designs, not from a single species. They come from 17 training sublibraries (Eterna player designs, Rfam windows, RNAmake designs, mutate-and-map) plus 6 test sublibraries (PMC10925082).
- **Every construct shares fixed flanks:**
  - 5′ `GGGAACGACUCGAGUAGAGUCGAAAA` (26 nt)
  - 3′ `AAAAGAAACAACAACAACAAC` (21 nt)

  We confirmed both by string match on 1,825 rows of the quick-start file (https://pmc.ncbi.nlm.nih.gov/articles/PMC10925082/ gives the same sequences). In those rows a 3′ barcode hairpin sits just upstream of the 3′ constant region; see Label.

## Label
- Columns (quick-start header, 416 columns): `sequence_id, sequence, experiment_type, dataset_name, reactivity_0001..reactivity_0206, reactivity_error_0001..reactivity_error_0206`. The full `train_data.csv` also has `reads, signal_to_noise, SN_filter`: this comes from the example header in https://github.com/DasLab/DataPrepRibonanzaKaggle2023, which we haven't opened on Kaggle myself. TODO: confirm the full column list and file size on Kaggle.
- There is one row per (sequence, experiment): `experiment_type` is `2A3_MaP` or `DMS_MaP`. A 2-channel per-nucleotide target therefore needs a pivot to one row per sequence.
- Units: unitless normalized reactivity. Profiles were "background subtracted based on the no modification control experiments and normalized so that the 90th percentile reactivity across all probed sequences was set to 1.0" (PMC10925082).
  - Values can be negative (15.6% of non-NaN values in our 1,825-row sample; min −7.9, max 18.3).
  - The Kaggle MAE clips to [0, 1] (PMC10925082).
- Readout: MaP (mutational profiling), with MarathonRT for DMS and SuperScript II for 2A3, processed by Ultraplex–Bowtie2–RNAFramework; "mutations and deletions, but not insertions" were counted (PMC10925082).
- Errors: `reactivity_error_*` come from counting statistics, with a pseudocount of 1 (PMC10925082).
- NaN positions (from our sample):
  - The first 26 positions (5′ flank) are always NaN.
  - The last 20, 41 or 51 positions of each sequence are NaN (3′ primer plus barcode hairpin). The paper: "Data in regions at very 5′ and 3′ ends could not be recovered…"; "3′ barcode hairpins had high estimated errors… were not included".
  - Columns past each sequence's length are also NaN, because sequences are padded to 206 columns.
- Filters: `SN_filter` = 1 if signal-to-noise > 1.00 and reads > 100 (PMC10925082). The Das lab repo says the flag "is not used to remove sequences" from the files. The paper counts "214,831 training sequences" with SNR > 1 in both DMS and 2A3 (PMC10925082). TODO: confirm whether `train_data_QUICK_START.csv` is exactly the SN_filter==1 subset.

## Task type
**Multi-label regression (nucleotide-level)**: two channels (2A3, DMS) per position. It can also be framed as two separate **Regression (nucleotide-level)** tasks, one per reagent. We recommend that: it keeps one label vector per row and lets QC treat the reagents separately, since they have different base specificity.

Either way this needs per-position labels (list-valued label columns in Parquet) plus a per-position mask for the NaN flanks and barcode. The current QC tool (scalar label per row) can't handle it as-is. A scalar fallback for QC exists: per-sequence mean reactivity, or the SNR itself as a regression target.

## Splits
- Upstream: train (~800k sequences released with data), public leaderboard test (300,000 sequences held out) and private leaderboard (1M sequences, mostly synthesized and probed *after* the competition started; lengths 207–457) (PMC10925082).
- Once the test labels are released there is a natural split by sublibrary (`dataset_name`) and by length (the private LB is length-extrapolation).
- Recommendation:
  - Hold out by sublibrary/design round, not at random.
  - Cluster (e.g. CD-HIT-EST or MMseqs2) *after masking the shared flanks and barcodes*, so the 47 nt of shared constant sequence doesn't dominate identity.
- Leakage risk: mutate-and-map sublibraries contain many single/double mutants of one parent. Eterna projects contain near-identical player designs for the same target structure. PK50/PK90 were also used in example leaderboards (https://github.com/DasLab/DataPrepRibonanzaKaggle2023).

## Metric
- Upstream: MAE over positions with values clipped to [0, 1] (PMC10925082). For secondary structure the paper uses F1.
- For diagnostics we suggest also reporting per-sequence Pearson/Spearman, per reagent, restricted to unmasked positions, so that sequences with high overall reactivity don't dominate.

## Known confounders
- **Shared flanks:** 26 nt at the 5′ end and 21 nt at the 3′ end are identical in every construct, plus barcode hairpins. Models may learn position-specific offsets. Mask these before any similarity or QC computation.
- **Position along the read:** MaP reverse transcription runs 3′→5′ from the primer. Signal attenuation and error with distance from the primer is plausible, but the preprint doesn't quantify it. TODO: check the per-position mean reactivity and error vs. position.
- **SNR / read depth per construct and per sublibrary:** `reads` and `signal_to_noise` vary by library, so a model or QC feature that predicts SNR predicts label quality.
- **Sublibrary / batch:** the 17+6 sublibraries differ in design source (Eterna vs Rfam vs mutate-and-map), in length and possibly in sequencing run. `dataset_name` is probably highly decodable from sequence.
- **Base identity:** DMS reactivity is concentrated on A and C, so nucleotide composition alone predicts a large share of DMS variance.
- **GC content and designed-structure bias:** Eterna designs are biased toward stable GC-rich helices and GAAA-type loops. The OpenKnot libraries are enriched for pseudoknots.
- Normalization is global (90th percentile across all probed sequences), so between-library normalization differences carry into the labels.

## License
- The Kaggle data page shows the license as "Subject to Competition Rules" (rendered page https://www.kaggle.com/competitions/stanford-ribonanza-rna-folding/data).
- A web-search snippet of the rules page (https://www.kaggle.com/competitions/stanford-ribonanza-rna-folding/rules) gives "data access and use license is CC-BY 4.0". We couldn't render the rules page itself. TODO: verify the CC BY 4.0 wording on the rules page while logged in to Kaggle.
- The preprint is CC BY 4.0 (PMC10925082); that covers the paper, not necessarily the data.
- Data deposited in RMDB would be CC0 (RMDB: "Database content (RDAT files, metadata, thumbnails): CC0 1.0", https://rmdb.stanford.edu/about/). TODO: check which Ribonanza profiles are in RMDB.
- Redistribution looks allowed with attribution if CC BY 4.0 is confirmed. Until then, keep it recipe-only.

## Triage notes
- Size: ~2 million sequences in total (Das lab news, https://daslab.stanford.edu/news/, "2.1M"). The Kaggle training set is ~800k sequences × 2 reagents. The quick-start CSV is 550.7 MB (HF mirror file size). TODO: size of the full `train_data.csv` and the test-label files.
- Format: CSV (wide: 206 reactivity + 206 error columns). Kaggle submissions were Parquet (per the 2nd-place README, https://github.com/hoyso48/Stanford---Ribonanza-RNA-Folding-2nd-place-solution). RMDB uses RDAT.
- Effort: medium. The training data is task-ready, but a recipe needs to:
  - pivot to one row per sequence with two list-valued targets and a mask;
  - handle Kaggle authentication (downloads need a Kaggle account and acceptance of the rules);
  - find the post-competition test labels for a proper held-out split.

  At full size it's large for an RNA-FM embedding cache. Subsample (e.g. SN_filter==1, a few sublibraries) for a starter.
- Open questions:
  - Is the data CC BY 4.0 (rules page), and do the post-competition test labels (Table S10 / Google Drive) carry the same license?
  - Use the Kaggle release or a later curated release (e.g. "Ribonanza+", mentioned only in a search snippet)? TODO: verify it exists.
  - Which subset do we start with: one reagent, SN_filter==1, train sublibraries only?
  - Can the diagnostics layer (WP3) handle nucleotide-level targets by the hackathon, or do we start with a scalar proxy?
