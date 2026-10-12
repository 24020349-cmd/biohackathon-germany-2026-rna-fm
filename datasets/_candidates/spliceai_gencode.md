# SpliceAI / GENCODE splice-site data (subsampled)

Predict, for every nucleotide of a pre-mRNA (gene-body) sequence, whether it is a splice acceptor, a splice donor or neither, from the genomic sequence plus flanking context.

**Status:** candidate. Natively Multi-class classification (nucleotide-level, 3 classes); does not fit the current QC tool as-is. A subsampled window-level version (binary, "is the centre position a donor/acceptor") would fit.

## Biological question
Can a model recognise real splice sites in their native context: the core donor/acceptor motifs (GT/AG plus the extended consensus, branch point, polypyrimidine tract), and also the longer-range determinants (exon/intron length, exon-definition signals, splicing enhancers/silencers) that separate the few real GT/AG sites from the very many decoy GT/AG dinucleotides in a gene? SpliceAI's main result was that accuracy keeps rising with context up to 10 kb flanks, so the full task probes long-range sequence understanding, not only motif matching.

## Source
- Publication: Jaganathan et al. 2019, Cell, "Predicting splicing from primary sequence with deep learning", https://doi.org/10.1016/j.cell.2018.12.015 (DOI as linked from the Illumina README, https://github.com/Illumina/SpliceAI). Full text not open (Cell/ScienceDirect returned 403; not in PMC per Europe PMC, PMID 30661751). Setup details below come from secondary sources, cited per claim.
- Data: no ready-made labelled dataset is distributed. The "SpliceAI train code" (scripts `create_datafile.py`/`create_dataset.py` plus the gene table they read) is on Illumina BaseSpace, https://basespace.illumina.com/s/5u6ThOblecrh, as the README of the independent PyTorch reimplementation says (https://github.com/dohlee/spliceai-pytorch). These scripts need the hg19 reference and write HDF5 files: `datafile_train_all.h5` (27G), `datafile_test_0.h5` (2.4G), `dataset_train_all.h5` (5.4G), `dataset_test_0.h5` (0.5G) (sizes from the same README). The gene table is `canonical_dataset.txt` (Illumina/SpliceAI issue #87, https://github.com/Illumina/SpliceAI/issues/87). TODO: download the BaseSpace bundle and check its contents, its version/date and any licence file. Alternative: rebuild from GENCODE (or MANE) plus the genome ourselves, as OpenSpliceAI does (https://github.com/Kuanhao-Chao/OpenSpliceAI, GPL-3.0 per the GitHub API; take the method only, not the code, if we want Apache-2.0).
- Processing level: L2 curated. The annotation and the gene table are curated, but windows, labels and subsampling have to be built by us. There is no task-ready file.

## Input
- Original setup: one gene at a time (the pre-mRNA from transcript start to end, on the gene's strand), cut into blocks with a 5,000 nt labelled centre plus 5,000 nt flanks on each side (15,000 nt per block for the 10k model; step 5,000; padded with N where the gene or context runs out). This is described for SpliceAI and replicated by OpenSpliceAI (https://pmc.ncbi.nlm.nih.gov/articles/PMC12575001/). Models were trained with flanking context of 80, 400, 2,000 and 10,000 nt (same source).
- Alphabet: DNA (A/C/G/T) from hg19/GRCh37. N appears in the reference and as padding. RNA models need T→U in the adapter.
- Species: human only.
- A subsampled version could be (our design, not an existing release): (a) windows of fixed length L (e.g. 400–1,000 nt, set by the model context of the RNA FMs) centred on each annotated donor/acceptor, plus matched negatives. Negatives would be centred on non-splice GT/AG dinucleotides from the same genes (the hard ones) and optionally on random positions; this gives window-level binary or 3-class labels. Or (b) shorter blocks (e.g. 1–5 kb) kept at per-nucleotide labels, subsampling genes rather than positions.

## Label
- Original: a one-hot vector per nucleotide over {neither, acceptor, donor} for the labelled centre (https://pmc.ncbi.nlm.nih.gov/articles/PMC12575001/). Labels come from annotation, not measurement: the exon boundaries of one "principal" transcript per protein-coding gene from GENCODE V24lift37. The paper says it "extracted 20,287 protein-coding gene annotations, selecting the principal transcript when multiple isoforms were available"; ties were broken by the longest coding transcript (quoted in https://github.com/Illumina/SpliceAI/issues/87, with the author's reply).
- Extreme class imbalance: splice sites are a tiny fraction of gene-body positions. TODO: compute the exact fraction from the rebuilt data. Sites used by non-principal isoforms are labelled "neither", so some "negatives" are real splice sites. The paper also trained a variant with GTEx-supported novel junctions; TODO: check in the Cell STAR Methods whether that model is part of the released train code.
- In a subsampled window version: label = class of the centre position (donor / acceptor / non-site). Class balance is chosen by us.

## Task type
Native: **Multi-class classification (nucleotide-level)** (3 mutually exclusive classes per position). This could also be treated as **Token classification**. The closed list has no "multi-class nucleotide-level" value; "Multi-label classification (nucleotide-level)" with two labels (donor, acceptor) is the nearest fit in the gb-data schema. TODO: decide which label the schema extension uses. Recommended for the hackathon: a subsampled **Binary classification** per site type (donor-vs-decoy and acceptor-vs-decoy windows, centred GT/AG), or **Multi-class classification** (donor/acceptor/decoy). That runs in the existing QC tool (binary only) and fits short-context RNA FMs. Keep a small per-nucleotide variant as a stretch goal, since it needs the per-position label extension.

## Splits
- Upstream: by chromosome. Train on chr 2, 4, 6, 8, 10–22, X, Y; test on chr 1, 3, 5, 7, 9 (https://pmc.ncbi.nlm.nih.gov/articles/PMC12575001/). The original test genes were restricted to genes that Ensembl BioMart classifies as having no paralogs. OpenSpliceAI, re-checking with minimap2, still found 0.71% of MANE transcripts on those chromosomes paralogous to training sequences (same source).
- Recommendation: keep the chromosome split (it is the field standard and makes results comparable) and hold out one training chromosome as validation. Apply paralog filtering across splits (sequence-identity clustering, e.g. MMseqs2/minimap2) and keep negatives from the same genes in the same split as their positives. Subsampled windows from overlapping genes, or from both strands of the same locus, must not cross splits.

## Metric
- Upstream: top-k accuracy (k = number of true sites; the fraction of true sites among the k top-scored positions) and AUPRC, per site type (https://pmc.ncbi.nlm.nih.gov/articles/PMC12575001/ describes this for SpliceAI-Keras and OSAI).
- Recommended: AUPRC for per-nucleotide or imbalanced framings (AUROC is inflated by the huge number of easy negatives). For a balanced subsampled window task, AUROC plus AUPRC. Report donor and acceptor separately.

## Known confounders
- **GT/AG dinucleotide**: nearly all positives have GT (donor) or AG (acceptor) at fixed offsets. If negatives are random positions, the dinucleotide alone nearly solves the task, so negatives must be decoy GT/AG. Non-canonical sites (GC-AG, AT-AC) are rare and give a small hard subset.
- **Exon vs intron composition**: exons are GC-richer and have coding periodicity, and flanking windows around true sites straddle an exon–intron boundary while decoys mostly sit inside introns. GC content and codon periodicity on one side of the window can predict the label. Match negatives by position (intronic vs exonic decoys) and check GC per window half.
- **Annotation-as-label**: only one principal transcript per gene is labelled, so real alternative sites are negatives. The model is rewarded for predicting the principal isoform, not for learning splicing.
- **Gene-level effects**: longer genes contribute more negatives; there may be distance-to-TSS/TES effects, and the N padding near gene ends is a positional tell in block framings.
- **Leakage**: paralogs and processed pseudogenes across chromosomes (see Splits). Overlapping blocks within a gene are fine only if the whole gene stays in one split.
- **Pretraining overlap**: genomic FMs pretrained on hg38 have seen these sequences. RNA FMs pretrained on mature transcripts have seen only exonic sequence, which could itself act as an exon/intron tell.

## License
- GENCODE annotations: TODO: check the GENCODE data release/usage terms page (https://www.gencodegenes.org/) for the exact wording. GENCODE data are generally treated as openly usable, but this was not verified here.
- hg19 reference (UCSC/GRC): TODO: confirm the terms for redistributing derived sequence windows.
- SpliceAI code: PolyForm Strict License 1.0.0. Trained models: CC BY-NC 4.0. Precomputed scores: free for academic/non-profit use only (https://github.com/Illumina/SpliceAI README). The BaseSpace "train code" bundle: licence not stated anywhere we read. TODO: check inside the bundle. Because of PolyForm Strict and the unknown train-code licence, **rebuild the dataset from GENCODE + genome with our own code** rather than redistributing Illumina's generated files.
- OpenSpliceAI code: GPL-3.0 (GitHub API for Kuanhao-Chao/OpenSpliceAI); its paper is CC-BY 4.0 (https://pmc.ncbi.nlm.nih.gov/articles/PMC12575001/).

## Triage notes
- Size: full original ~20k genes, HDF5 files of 0.5–27 GB (https://github.com/dohlee/spliceai-pytorch). A subsampled window set would be about 10^4–10^5 rows (our choice).
- Format: upstream is a tab-separated gene table (`canonical_dataset.txt`) plus scripts that generate HDF5. We would write CSV/Parquet windows.
- Effort: medium. The recipe is straightforward (GTF + FASTA → windows), but we have to make and document design choices (annotation version: GENCODE V24lift37/hg19 to match SpliceAI vs current GENCODE/MANE on GRCh38; decoy sampling; window length; paralog filtering). The per-nucleotide version is painful (needs the schema extension and large files).
- Open questions:
  - Match SpliceAI exactly (V24lift37, hg19, chromosome split) for comparability, or use MANE on GRCh38?
  - Window length: set by the shortest-context RNA FM in the model set?
  - Negative design: decoy GT/AG only, or a mix with random positions (reported separately)?
  - Include non-principal-isoform sites as positives, as a separate class, or exclude them from negatives?
  - TODO: check the BaseSpace bundle contents and licence, and whether the GTEx-junction training set is included.
