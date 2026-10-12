# Diagnostics

What did the model learn? Each diagnostic reads cached embeddings, never a model
directly, and reads all data through `load_dataset`.

- **Confounder decodability**: can GC content, length or MFE be read out of the
  embeddings?
- **Residual signal**: does a model beat the baseline built from QC features
  alone?
- **Debiasing gap**: how much does a score move from the original splits to
  QC-cleaned ones (matched negatives, grouped splits)?
- **Leakage cost**: how much does a score move when leaked test sequences are
  removed?
