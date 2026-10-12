# Shared code

Code that more than one part of the repository uses: the metadata validator,
the dataset build step, the model adapter interface, the embedding cache and the
probe runner.

This is not an installable package. Run code from the repository root, for
example `uv run python -m diagnostics.<name>`, so that `shared` is importable.
