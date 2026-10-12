# Model adapters

One folder per model. An adapter is the only place that knows about its model:
the alphabet (U or T), the context length, tokenization, and how tokens map back
to nucleotides. It runs in its own environment and writes embeddings to the
embedding cache. Diagnostics read the cache and never import a model.

To add one, copy `_template/` to a folder named after the model, in lowercase
with underscores so that it is importable (`rinalmo`, `rna_fm`), and fill in:

| File | What it holds |
|---|---|
| `README.md` | The model card: source, weight license, input requirements |
| `pyproject.toml` | The model's environment |
| `adapter.py` | The adapter |

- **Weight license**: the README states the license of the original weights.
  Some are non-commercial.
- **No weights in the repository**: the README says where to get them.
