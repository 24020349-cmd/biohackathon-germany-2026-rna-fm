"""Where the data is, and load_dataset for the datasets built here.

The data root is the folder that HACKATHON_DATA names, or data/ in the
repository (see "Where the data goes" in datasets/README.md).

load_dataset and get_dataset_info stand in for the functions of the same names
in genomic-benchmarks-data until it reads a local folder. A collection that the
build step wrote to the data root is read from there: a split from the file
that its dataset_url names, next to the metadata, after a check of the file's
SHA-256. Any other collection goes to genomic-benchmarks-data. load_dataset
returns every column of the split, `id` included.
"""

import hashlib
import json
import os
from pathlib import Path
from urllib.parse import urlparse

import genomic_benchmarks_data
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def data_root():
    """The data root: HACKATHON_DATA, or data/ in the repository."""
    return Path(os.environ.get("HACKATHON_DATA") or ROOT / "data").resolve()


def sha256(path):
    """The SHA-256 of a file."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def local_entry(collection, dataset):
    """The folder of a collection in the data root and the dataset's metadata
    entry, or None if the collection isn't in the data root."""
    path = data_root() / collection / f"{collection}_metadata.json"
    if not path.is_file():
        return None
    for entry in json.loads(path.read_text())["datasets"]:
        if entry["dataset_name"] == dataset:
            return path.parent, entry
    raise KeyError(f"{path} has no dataset {dataset}: build it first")


def get_dataset_info(collection, dataset):
    """The dataset's metadata entry, without its split_metadata."""
    local = local_entry(collection, dataset)
    if local is None:
        return genomic_benchmarks_data.get_dataset_info(collection, dataset)
    return {key: value for key, value in local[1].items() if key != "split_metadata"}


def load_dataset(collection, dataset, split):
    """The rows of a split, with all their columns."""
    local = local_entry(collection, dataset)
    if local is None:
        return genomic_benchmarks_data.load_dataset(collection, dataset, split,
                                                    columns="all")
    folder, entry = local
    if split not in entry["split_metadata"]:
        raise KeyError(f"dataset {dataset} has no split {split}")
    info = entry["split_metadata"][split]
    path = folder / Path(urlparse(info["dataset_url"]).path).name
    if sha256(path) != info["sha256"]:
        raise ValueError(f"{path} differs from its metadata: build {dataset} again")
    return pd.read_csv(path)
