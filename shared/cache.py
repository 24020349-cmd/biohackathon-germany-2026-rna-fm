"""The embedding cache, as "Embedding cache" in shared/README.md says.

The embedding runner (embed.py) writes the entries. A diagnostic reads them
with load_embeddings, which refuses a missing or stale entry.

Not yet: reading nucleotide-level entries.
"""

import hashlib
import json

import numpy as np

from shared.data import ROOT, data_root, get_dataset_info, load_dataset
from shared.split_hash import split_hash

# The adapter's files, in the order that adapter_hash reads them.
ADAPTER_FILES = ("adapter.py", "pyproject.toml", "uv.lock")


def entry_path(model, variant, level, collection, dataset, major_version, split, seq_col):
    """The folder of one cache entry."""
    return (data_root() / "cache" / model / variant / level / collection / dataset
            / major_version / split / seq_col)


def adapter_hash(model):
    """SHA-256 over the adapter's files, one after the other."""
    digest = hashlib.sha256()
    for name in ADAPTER_FILES:
        digest.update((ROOT / "models" / model / name).read_bytes())
    return digest.hexdigest()


def check_entry(path, current):
    """Why the entry at path can't be used, or None if it is up to date.
    current gives the split_hash and adapter_hash that it must have."""
    if not (path / "run.json").is_file():
        return "there is no such entry"
    run = json.loads((path / "run.json").read_text())
    stale = [key for key, value in current.items() if run[key] != value]
    if stale:
        return f"the entry is stale: {' and '.join(stale)} changed"
    return None


def load_embeddings(model, variant, collection, dataset, split):
    """The rows of a split, as load_dataset returns them, and their cached
    sequence-level embeddings: one row per row of the split, with the
    embeddings of the sequence columns side by side, in seq_col order."""
    info = get_dataset_info(collection, dataset)
    rows = load_dataset(collection, dataset, split)
    current = {"split_hash": split_hash(rows, info["seq_col"]),
               "adapter_hash": adapter_hash(model)}
    parts = []
    for seq_col in info["seq_col"]:
        path = entry_path(model, variant, "sequence", collection, dataset,
                          info["major_version"], split, seq_col)
        reason = check_entry(path, current)
        if reason:
            raise ValueError(f"{path}: {reason}. Run shared.embed")
        with np.load(path / "embeddings.npz") as npz:
            if npz["id"].tolist() != rows["id"].tolist():
                raise ValueError(f"{path}: the ids differ from the split's")
            parts.append(npz["embedding"])
    return rows, np.hstack(parts)
