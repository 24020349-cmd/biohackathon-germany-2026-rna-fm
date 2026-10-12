"""Recipe for planted_gc.

Random RNA sequences, where the label says whether a sequence contains MOTIF,
and GC content is planted as a shortcut: positives draw their GC content from a
higher range than negatives. Nothing is downloaded, so raw_dir stays empty.

Only random.Random.random() draws numbers: Python keeps its sequence the same
across versions for the same seed, which its other methods don't promise.

See "Building a dataset" in datasets/README.md.
"""

import random

import pandas as pd

SEED = 0
SIZES = {"train": 2000, "val": 500, "test": 500}
MOTIF = "UGCAUG"
LENGTH = (100, 300)  # nucleotides, both ends included, the same for both labels
GC = {0: (0.35, 0.55), 1: (0.45, 0.65)}  # the range of GC content, per label


def nucleotides(rng, length, gc):
    """A random sequence in which each nucleotide is G or C with probability gc."""
    letters = []
    for _ in range(length):
        r = rng.random()
        if r < gc:
            letters.append("G" if r < gc / 2 else "C")
        else:
            letters.append("A" if r < (1 + gc) / 2 else "U")
    return "".join(letters)


def row(rng):
    label = int(rng.random() < 0.5)
    length = LENGTH[0] + int(rng.random() * (LENGTH[1] - LENGTH[0] + 1))
    low, high = GC[label]
    gc = low + rng.random() * (high - low)
    sequence = nucleotides(rng, length, gc)
    while MOTIF in sequence:
        sequence = nucleotides(rng, length, gc)
    if label:
        start = int(rng.random() * (length - len(MOTIF) + 1))
        sequence = sequence[:start] + MOTIF + sequence[start + len(MOTIF):]
    return sequence, label


def build(raw_dir):
    rng = random.Random(SEED)
    return {split: pd.DataFrame([row(rng) for _ in range(size)],
                                columns=["sequence", "label"])
            for split, size in SIZES.items()}
