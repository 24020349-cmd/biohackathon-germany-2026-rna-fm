# <dataset_name>

<One sentence: what is predicted from what.>

## Biological question

<What a model that solves this task would have to know.>

## Source

- Publication: <DOI>
- Data: <URL of the files the recipe downloads, with their version or release date>
- Processing level: <L2 curated | L3 task-ready>

## Input

<The sequence column(s): what each sequence is (for example a 3' UTR, or an
exon with flanks), the alphabet as upstream provides it, and the length range.>

## Label

<The label column, its units, and how it was measured and derived. For
classification, what each class means.>

## Splits

<How train, validation and test are made (random, by gene, by family), and why.>

## Metric

<For example AUROC or Spearman, and why it suits the task.>

## Known confounders

<Properties that could predict the label without the biology: GC content,
length, batch, cell line, overlap between splits. "None known" is an answer; an
empty section is not.>

## License

The upstream license, where it was read, whether it permits redistribution and
the evidence go in `licence` in `dataset.json`.

- This dataset: <CC BY 4.0 where upstream allows it; otherwise upstream's
  terms, for example CC BY-NC 4.0. If upstream forbids redistribution: recipe
  only, no data released.>
