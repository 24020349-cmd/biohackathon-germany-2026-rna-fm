# beacon_isoform

The model predicts the `proximal_isoform_proportion` of a synthetic 3' UTR reporter variant from its 186-nucleotide sequence by learning how the polyadenylation signal and the sequence around it determine how often the RNA is cut at the nearer of the reporter's two sites.

## Biological question

The biological question is how the sequence around a polyadenylation site decides where the RNA molecule is cut and finished.

When a gene has two or more polyadenylation sites, the cell has to choose one. Choosing the nearer site shortens the 3' UTR and choosing the farther one lengthens it. That choice changes which regulatory sites the RNA carries, so it affects how stable the RNA is and how much protein is made.

For the Isoform dataset, the question is narrower: given the stretch of RNA around the nearer site, how strongly does it attract the cutting machinery compared with the farther site?

A model that solves this task has to learn to:

- Recognize the core signal. The sequence AATAAA is the main signal, and the model has to tell it from weaker variants.
- Read the neighbouring sequence. Bases before and after the signal strengthen or weaken its use. Certain short motifs before the signal increase its use, while others after it decrease it.
- Use position. The same motif has a different effect depending on how far it is from the signal.
- Combine effects. A weak signal with strong neighbouring motifs can beat a strong signal with weak ones, so the motifs interact rather than add up.

## Source

- Publication: 10.48550/arXiv.2406.10391
- Data: https://drive.google.com/drive/folders/19ddrwI8ycvIxkgSV3gDo_VunLofYd4-6
- Processing level: L2 curated | L3 task-ready

## Input

Each input sequence is a 186-nucleotide synthetic 3' UTR from a reporter gene, written as DNA. Its proximal polyadenylation signal sits near the middle, flanked on one or both sides by roughly 20 to 45 random bases, with fixed sequence at both ends of the window. The model's task is to read the sequence and predict what share of the reporter's RNA molecules will be cut at that proximal site rather than at a second site further downstream.

## Label

`proximal_isoform_proportion` is the fraction of RNA molecules from one reporter variant that were cut at the nearer of its two polyadenylation sites.

Each reporter in the dataset carries two polyadenylation signals:

- Proximal site: the one closer to the end of the coding sequence. Its surroundings are randomized in the experiment.
- Distal site: the one further downstream.

When the RNA is transcribed, each molecule is cut at one of the two sites. A cut at the proximal site gives a short 3' UTR and a cut at the distal site gives a long one. These two lengths are the two isoforms.

The label is then:

proximal isoform proportion = reads cut at the proximal site / all reads for that variant


## Splits

The APA Isoform splits in BEACON are random, made over individual sequence variants pooled from nine reporter libraries to ensure each library should be represented equally in the test set, and the test set should contain high-quality sequences. The paper's stated reason is balance and label quality, not avoiding similarity between splits. 

- Pool: 12 random 3' UTR MPRA libraries were processed, and 9 were used. The other 3 were held out and not used. Only HSPE1 and WHAMMP2 Held-out libraries were used only in a separate generalization experiment.
- Ordering: the sequences of each library are shuffled and taken in descending read count, then the libraries are interleaved round-robin, one sequence per library at a time. The paper says this gives the test set an equal number of high-read-count sequences from each library. Paper gives train/val/test as 145,463 / 33,170 / 49,755, which is roughly 64% / 15% / 22% sequences.
- Test: the top 10% by read count are kept, and the most highly expressed of those become the test set.
- Train: the remaining sequences go to the front of the combined list, and that set is shuffled again.
- Validation: Not described
- Label quality: the measured isoform proportion depends heavily on read depth, so high-read-count sequences give more reliable labels.
- Test set quality: the most reliable measurements are kept for the test set, while some are kept for training.

Pool information obtained from Bogard et al. (10.1016/j.cell.2019.04.046)

| Library | Sequences | Role in Bogard et al. | Randomized region |
|---|---|---|---|
| TOMM5 | 204,151 | trained on | upstream of the proximal PAS |
| TOMM5 | 216,234 | trained on | upstream of the proximal PAS and the CSE |
| TOMM5 | 33,304 | trained on | upstream and downstream of the proximal PAS |
| TOMM5 | 165,642 | trained on | upstream, and downstream about 225 nt away |
| AARS | 22,353 | trained on | upstream and downstream of the proximal PAS |
| ATR | 201,432 | trained on | upstream and downstream of the proximal PAS |
| SOX13 | 126,240 | trained on | upstream and downstream of the proximal PAS |
| Alien1 | 772,347 | trained on | whole 3' UTR |
| Alien2 | 602,450 | trained on | whole 3' UTR |
| HSPE1 | 371,995 | held out | upstream and downstream of the proximal PAS |
| SNHG6 | 447,817 | held out | upstream, downstream and the CSE |
| WHAMMP2 | 159,824 | held out | upstream and downstream of the proximal PAS |
| Human PAS | 1,085 | held out | not randomized |

## Metric

The evaluation metric according to the paper is the R² value (coefficient of determination). genomic-benchmarks-data however notes Spearman correlation.

## Known confounders

Bogard et al. (10.1016/j.cell.2019.04.046) does name several factors that bias the measurements and says how it handles them. It does not discuss train/test similarity as a risk.

- Long A-runs can cause the reverse transcription to prime inside the sequence instead of at the real poly(A) tail. Thus sequences with more than 75% A in a 12 to 20 bp window are removed. But his may still be a present confounder.
- Each library has a different distal site, which adds a constant bias toward the distal isoform.
- Some libraries vary little in isoform use, so their R² is lower although the prediction error is the same.
- Single cell line: all libraries were measured in HEK293 cells
- RNA reads to be quantified afterwards are matched to a sequence variant by the smallest Hamming distance i.e. no modern alignment performed
- Similarity between splits: near-identical sequences can fall in both train and test, since the split is random and no similarity filter is applied.


## License

This dataset: Apache-2.0 according to [RNABenchmark/LICENCE](https://github.com/terry-r123/RNABenchmark/LICENCE)
However primary data is stored without explicit license information within a [google drive](https://drive.google.com/drive/folders/19ddrwI8ycvIxkgSV3gDo_VunLofYd4-6?usp=sharing)
