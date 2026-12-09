# Adapter base

Shared code for all model adapters: reading the input and writing
`embeddings.npz` ([contract](../models/README.md)). An adapter subclasses it and implements only its model-specific part. At the momet, it depends only on numpy and pandas.

Each model installs it into its own environment, in
`models/<name>/pyproject.toml`:

```toml
dependencies = ["adapter-base", ...]

[tool.uv.sources]
adapter-base = { path = "../../adapter_base", editable = true }
```

It lives here, not in `models/`, because every folder in `models/` must be a model: `shared/check_structure.py` requires each one to have the files of `models/_template/`, and CI runs that check on every pull request.
