"""Adapter for <model name>.

Everything specific to this model happens here and nowhere else: converting U/T
to the model's alphabet, handling sequences longer than its context window
(truncation or chunking), tokenization, and mapping tokens back to nucleotides.

The adapter runs in this folder's environment, loads the weights, and writes
embeddings to the embedding cache.
"""
