"""Where the data is, and load_dataset for all datasets.

The data root is the folder that HACKATHON_DATA names, or data/ in the
repository (see "Where the data goes" in datasets/README.md).

load_dataset and get_dataset_info read through genomic-benchmarks-data. A
collection that the build step wrote to the data root is added to it as a
local collection first, so its splits are read from there: from the file that
each dataset_url names, next to the metadata, after a check of the file's
SHA-256. load_dataset returns every column of the split, `id` included.
"""

import os
from pathlib import Path

import genomic_benchmarks_data

ROOT = Path(__file__).resolve().parents[1]


def data_root():
    """The data root: HACKATHON_DATA, or data/ in the repository."""
    return Path(os.environ.get("HACKATHON_DATA") or ROOT / "data").resolve()


def add_local(collection):
    """Adds the collection to genomic-benchmarks-data if the build step wrote
    it to the data root. Each call reads the data root again, because it can
    change while a process runs."""
    folder = data_root() / collection
    if (folder / f"{collection}_metadata.json").is_file():
        genomic_benchmarks_data.add_local_collection(folder)


def get_dataset_info(collection, dataset):
    """The dataset's metadata entry, without its split_metadata."""
    add_local(collection)
    return genomic_benchmarks_data.get_dataset_info(collection, dataset)


def load_dataset(collection, dataset, split):
    """The rows of a split, with all their columns."""
    add_local(collection)
    return genomic_benchmarks_data.load_dataset(collection, dataset, split,
                                                columns="all")
