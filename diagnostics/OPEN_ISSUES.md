# WP3: open follow-ups

Open points from the review and testing of the WP3 framework (PR #94 and its
follow-up PR #118). Fixed points are listed in [TESTING.md](TESTING.md) and in
PR #118. Tick a point off, or move it into a GitHub issue, when someone takes
it on.

## Need agreement with other work packages first

- [ ] **Formats for per-nucleotide labels and attention maps** (#102, #95).
  Until they are agreed, the structure analyses (`structure`, `maps`,
  `archive`) work on the teaching files only, and nobody can contribute a
  per-nucleotide dataset or an adapter with attention maps that the
  framework reads. Once agreed: Parquet/list labels in `shared/build.py`,
  and a map level in the adapter contract (`models/README.md`).
- [ ] **What each WP3 diagnostic needs from WP1 and WP2** (#102, #95):
  labels, splits, group columns, cleaned counterparts and similarity hits from
  WP1; sequence and nucleotide embeddings, maps and untrained variants from
  WP2.

## Other work packages

- [ ] **structRFM and sequences longer than 512 nt** (#7, WP2). The limit is the
  model's; the adapter stops instead of truncating or chunking, so datasets
  with longer RNAs can't use structRFM.

## When polishing and finalising

- [ ] **Names of the two local-window controls.** `builtin_local_window` (the
  baseline built into `structure`/`archive`) and the `local_window` adapter
  have provisional names. Decide whether both are needed and name them
  clearly; see "Two different local window controls" in
  [USER_GUIDE.md](USER_GUIDE.md).
