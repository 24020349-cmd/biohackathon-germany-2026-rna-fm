# EternaBench

Two task families from Eterna Cloud Lab designs:
- **ChemMapping:** per-nucleotide 1M7 SHAPE reactivity predicted from the sequence of synthetic RNA designs.
- **Riboswitch:** MS2 binding affinity with and without a small-molecule ligand, and the activation ratio, predicted from the sequence of designed riboswitches.

**Status:** candidate. ChemMapping is Regression (nucleotide-level) and doesn't fit the scalar QC tool as-is. Riboswitch is Regression (scalar `log_AR` or `logkd_*`) and fits as-is. We recommend starting with Riboswitch.

## Biological question
- ChemMapping: which nucleotides are unpaired or flexible in the folded ensemble, i.e. secondary-structure ensemble knowledge. Upstream it is evaluated against the p(unpaired) of thermodynamic packages.
- Riboswitch: how strongly the RNA binds MS2 coat protein in the ligand-free and ligand-bound states. That depends on the two-state thermodynamic ensemble of the designed switch: aptamer (FMN, theophylline or tryptophan) vs. MS2 hairpin formation. Solving it takes multistate folding energetics, not just MFE structure.

## Source
- Publication: Wayment-Steele HK, Kladwang W, Strom AI, ... Das R. "RNA secondary structure packages evaluated and improved by high-throughput experiments." *Nat Methods* 19:1234–1242 (2022), [doi:10.1038/s41592-022-01605-0](https://doi.org/10.1038/s41592-022-01605-0) (PubMed 36192461, PMC9839360).
- Data:
  - GitHub https://github.com/eternagame/EternaBench, `data/` folder (last push 2022-06-10, per the GitHub API). Files we downloaded and inspected:
    - `EternaBench_ChemMapping_Filtered_10Jul2021.json.zip`
    - `EternaBench_ChemMapping_Full_10Jul2021.json.zip`
    - `EternaBench_ChemMapping_Test60Filt_25Jan2022.json.zip`
    - `EternaBench_Riboswitch_Filtered_23May2022.json.zip`
    - `EternaBench_Riboswitch_Full_23May2022.json.zip`
    - `EternaBench_Riboswitch_Test80Filt_23May2022.json.zip`
  - Zenodo archive "EternaBench v 2.1.0", [doi:10.5281/zenodo.6259299](https://doi.org/10.5281/zenodo.6259299), published 2022-02-24, 489 MB zip (Zenodo API). It *predates* the 23 May 2022 riboswitch files on GitHub master, so pin a GitHub commit rather than relying on Zenodo.
  - The raw ChemMapping RDATs come from RMDB (https://rmdb.stanford.edu), per the repo README.
- Processing level: L3 task-ready. Filtered and redundancy-reduced (CD-HIT-EST 80%) tables with a sequence and target per row.

## Input
- RNA in the U alphabet (`A/C/G/U` only, no N), checked over all rows of the files above.
- ChemMapping (Filtered): 14,339 rows, 51–239 nt (median 107). All rows have `construct` = "EteRNA Cloud Lab", `modifier` = 1M7, 24 °C.
  - **Shared 3′ tail `AAAGAAACAACAACAACAAC`** in 14,336 of 14,339 sequences (the primer binding site; the paper excludes it from CD-HIT).
  - 5′ starts with `GGAAA` in 11,286 of them.
- Riboswitch (Filtered): 7,228 rows, 74–86 nt.
  - **Every sequence contains the MS2 hairpin `ACAUGAGGAUCACCCAUGU`** (7,228/7,228; the paper requires the canonical MS2 and ligand aptamers).
  - Ligand: FMN 6,402, theophylline 440, tryptophan 386. Switch type: OFF 4,767, ON 2,461.
- Species: none. These are synthetic player designs. Note the ChemMapping Filtered file also includes 1,628 `RYOS_I` rows (OpenVaccine mRNA-fragment designs).

## Label
- **ChemMapping** columns: `reactivity`, `errors`, `seqpos`, plus `signal_to_noise`, `EternaScore`, `structure` (target design), `Dataset` (round), `project_name`, `design_name`, `processing`.
  - `reactivity` is a list aligned to `seqpos` (0-based); in every row the two have the same length. It covers only part of the sequence (median 79% of positions; max `seqpos` is 67–102), so the 3′ primer region is not measured.
  - There are no NaNs inside the lists, but negative values occur.
  - Units: normalized 1M7 reactivity, unitless. `processing` shows per-round pipelines: overmodification correction, a ligation-bias correction whose value differs by round (e.g. 0.500, 0.382, 0.037), background subtraction, and normalization by `boxplot` or by the `GAGUA` reference hairpin. Measured by MAP-seq in 10 mM MgCl2, 50 mM Na-HEPES pH 8.0, 24 °C (PMC9839360).
  - `signal_to_noise` is a string such as `"medium:3.227"`. Category counts: medium 7,799, good 3,558, weak 2,028, strong 942, N/A 12.
  - Upstream analysis filters, from the paper (not applied in the file): "Nucleotides with reactivities less than zero or greater than the 95th percentile of the dataset were removed from analysis"; "Adenosine nucleotides preceded by 6 or more As were also removed" (PMC9839360).
- **Riboswitch** columns: `logkd_nolig`, `logkd_lig`, `logkd_nolig_scaled`, `logkd_lig_scaled`, `log_AR`, raw `KDON/KDOFF/Kd_ON/Kd_OFF`, `Activation Ratio`, `ligand`, `switch`, `Dataset` (12 datasets, e.g. `Ribologic_FMN` 2,140, `7_FMN` 1,438), `Player`, `Puzzle_Name`, plus aptamer and MS2 constraint strings.
  - `log_AR` ranges −3.72 to 4.09 (mean 0.40). `logkd_*` range ~0.93–7.55.
  - The paper describes the targets as "log(K_obs±lig/K_obs^ref)" (PMC9839360).
  - `scripts/GenerateRiboswitchDatasets.py` (lines 162–166, 225) confirms natural logs:
    - `logkd_nolig`/`logkd_lig` = ln(KDON or KDOFF, depending on the `switch` type);
    - `*_scaled` subtracts ln(min Kd within the round);
    - `log_AR` = ln(`Activation Ratio`).
  - TODO: concentration unit of the raw Kd (nM?).
  - Measured by RNA-MaP on Illumina chips with fluorescent MS2 coat protein at 37 °C (PMC9839360).
  - Filters: ">50 copies of the sequence" on the chip, canonical MS2 and aptamer present, CD-HIT-EST 80% (PMC9839360).

## Task type
- ChemMapping: **Regression (nucleotide-level)**, one reactivity per measured position. It needs a list-valued label plus a mask (or the `seqpos` alignment), so the current QC tool can't take it as-is.
- Riboswitch: three scalar framings:
  - **Regression** on `log_AR` (recommended: one scalar per row, fits the QC tool now);
  - **Multi-variable regression** on (`logkd_nolig`, `logkd_lig`);
  - **Binary classification** "switches vs. doesn't" (threshold on AR). That threshold is a design choice; upstream Eterna scoring exists but we didn't verify the threshold. TODO.

## Splits
- Upstream there is no train/test split for the benchmark itself: all filtered data is used to evaluate packages.
- For EternaFold, "Rounds 3,4,5,7,10,11" were used for training and holdout, with Rounds 0 and 1 reserved as test rounds (PMC9839360).
- `Test60Filt` (ChemMapping, 1,492 rows, 17 rounds) and `Test80Filt` (Riboswitch, 4,018 rows, 9 datasets) are test subsets filtered for similarity to the EternaFold training data (60% windowed Levenshtein and 80% respectively, per the paper). All 1,492 Test60Filt sequences are also in the Filtered file.
- Recommendation: split by `Dataset` (round / riboswitch library) rather than at random; e.g. hold out whole rounds, or `Ribologic_*` vs. player rounds.
- Leakage risk:
  - Players submit many variants per project or puzzle (`project_name`, `Puzzle_Name`), and designs share a target structure.
  - All ChemMapping constructs share the 20-nt 3′ tail; all riboswitches share the MS2 hairpin and the aptamer.
  - CD-HIT at 80% (upstream) still leaves 80%-identical pairs. Mask the constant regions before clustering.

## Metric
- Upstream ChemMapping: Pearson correlation between package p(unpaired) and reactivity, computed across all nucleotide positions of a dataset. Confidence intervals by 1,000-round bootstrap. Z-scores per dataset, averaged across datasets (PMC9839360; demo output in the repo README).
- Upstream Riboswitch: Pearson correlation of predicted vs. measured (log) Kfold / activation (README demo: "Ribologic FMN" Pearson ~0.37–0.64 across packages).
- For FM probing: Spearman/Pearson on `log_AR`, and per-sequence Pearson for ChemMapping.

## Known confounders
- **Shared constant regions:** the 3′ primer tail (ChemMapping), MS2 hairpin and aptamer (Riboswitch), and the 5′ GGAAA leader. Mask them before duplicate/leakage QC.
- **Round / batch:** per-round `processing` differs (normalization method, ligation-bias correction value) and the rounds were sequenced separately. `Dataset` is likely decodable from sequence (length differs by round, median 101–131 nt) and from player style.
- **SNR:** a four-level `signal_to_noise` category; weak-signal rows are noisier.
- **Design intent:** `structure` (the target design) and `EternaScore` are in the table. A model can learn "Eterna-style" helices (GC-rich stems, GAAA/UUCG loops) rather than general folding.
- **Riboswitch ligand/library:** mean `log_AR` differs by library (0.18 for `Ribologic_Trp` vs 0.71 for `7_FMN`, from the Filtered file). Library identity alone predicts part of the label; ON vs OFF switch type is also a strong covariate.
- **Position:** ChemMapping reactivity is only measured up to `seqpos` max (67–102), so position along the construct correlates with missingness.

## License
- The GitHub repo is MIT ("Copyright 2021 The Board of Trustees of the Leland Stanford Junior University"; GitHub API reports MIT; https://github.com/eternagame/EternaBench/blob/master/LICENSE). That is a software license; the repo holds both code and data.
- The Zenodo record license is "other-open" (Zenodo API, record 6259299).
- The underlying Cloud Lab RDATs come from RMDB, whose database content is CC0 1.0 (https://rmdb.stanford.edu/about/).
- The repo's `docs/Eternabench_external_dataset_license_info.csv` lists *publication* licenses for the external datasets. It records "CC BY NC 4.0" for the RYOS entries (e.g. https://rmdb.stanford.edu/detail/SHAPE_RYOS_0620). Those RYOS rows (1,628) are also inside the ChemMapping Filtered file.
- The riboswitch data were published in Andreasson et al. 2019 (bioRxiv 877183) and Wu et al. 2019 (ACS Synth Biol), per the README. TODO: license of those source datasets.
- Redistribution looks allowed (MIT/CC0) for the Cloud Lab rounds. Treat RYOS_I as possibly non-commercial, or drop it. The data license for derived redistribution is not stated explicitly beyond MIT.

## Triage notes
- Size:
  - ChemMapping: Filtered 14,339 rows (6.6 MB zipped), Full 41,876 rows (18.6 MB), Test60Filt 1,492 rows.
  - Riboswitch: Filtered 7,228 rows (1.2 MB), Full ~4.0 MB zipped, Test80Filt 4,018 rows.
  - The paper counts 12,711 ChemMapping constructs over 24 datasets, which equals the Filtered file minus the 1,628 RYOS_I rows, and 7,228 riboswitch constructs (PMC9839360).
- Format: pandas-style JSON (column → {index: value}). Despite the `.json.zip` name, the inner file is plain JSON also named `.json.zip`; some archives embed absolute paths (`/home/groups/rhiju/...`).
- Effort:
  - Riboswitch: easy. Small, scalar target, one row per sequence.
  - ChemMapping: medium. Needs a list-valued label, `seqpos` alignment and masking, and a decision on the SNR and outlier (<0, >95th percentile) filters.
- Open questions:
  - Is Riboswitch `log_AR` scalar regression enough as a starter, with ChemMapping deferred until nucleotide-level support exists?
  - Keep or drop the RYOS_I rows (license, and their origin differs from Cloud Lab)?
  - EternaBench ChemMapping and Ribonanza both come from Eterna/Das-lab MAP-seq with overlapping flanks. If both are included, check for cross-dataset sequence overlap.
  - Kd concentration unit and how the Activation Ratio was computed upstream (Andreasson et al.): TODO.
