"""Recipe for planted_gc_matched.

The rows of planted_gc, subsampled in each split so that both labels have the
same GC content: in each GC bin, as many rows of each label as the label with
fewer rows has there. This removes the planted shortcut, as matching negatives
to positives cleans a real dataset. It is planted_gc's cleaned counterpart for
the debiasing gap (diagnostics/README.md). Nothing is downloaded, so raw_dir
stays empty.

Only random.Random.random() draws numbers: Python keeps its sequence the same
across versions for the same seed, which its other methods don't promise.

See "Building a dataset" in datasets/README.md.
"""

import random

from shared.build import run_recipe

SEED = 0
BINS = 100  # GC-content bins of width 0.01


def match(table, rng):
    """The rows of table, with as many rows of each label in each GC bin as the
    label with fewer rows has there, chosen at random. They keep their order."""
    keys = [rng.random() for _ in range(len(table))]
    groups = {}
    for row, (sequence, label) in enumerate(zip(table["sequence"], table["label"])):
        gc_bin = (sequence.count("G") + sequence.count("C")) * BINS // len(sequence)
        groups.setdefault((gc_bin, label), []).append(row)
    keep = []
    for (gc_bin, label), rows in groups.items():
        size = min(len(groups.get((gc_bin, 0), [])), len(groups.get((gc_bin, 1), [])))
        keep += sorted(rows, key=keys.__getitem__)[:size]
    return table.iloc[sorted(keep)].reset_index(drop=True)


def build(raw_dir):
    rng = random.Random(SEED)
    return {split: match(table, rng)
            for split, table in run_recipe("planted_gc", raw_dir).items()}
