"""Adapter for k-mer frequencies: a control with no model.

The embedding of a sequence is the frequency of each k-mer, for k = 1 to 4,
side by side: 4 + 16 + 64 + 256 = 340 dimensions. U and T are the same
nucleotide, case is ignored, and a k-mer with any other symbol (N, -) is not
counted. The README gives the order of the dimensions.

It reads the sequences in ADAPTER_INPUT and writes embeddings.npz to
ADAPTER_OUT, as the contract in models/README.md says. It has one variant,
`default`, at `sequence` level only, and runs on the CPU whatever
ADAPTER_DEVICE says.
"""

import os
import sys
from pathlib import Path

import numpy as np

K = (1, 2, 3, 4)
DIMENSIONS = sum(4 ** k for k in K)
# Each byte's nucleotide: A 0, C 1, G 2, T or U 3, anything else -1.
CODE = np.full(256, -1)
for code, letters in enumerate(("Aa", "Cc", "Gg", "TtUu")):
    for letter in letters:
        CODE[ord(letter)] = code


def read_input(path):
    """The id and sequence columns of the tab-separated input."""
    with open(path) as handle:
        header = handle.readline().rstrip("\r\n").split("\t")
        rows = [line.rstrip("\r\n").split("\t") for line in handle]
    id_col, seq_col = header.index("id"), header.index("sequence")
    return [r[id_col] for r in rows], [r[seq_col] for r in rows]


def frequencies(sequence):
    """The frequencies of the k-mers of each k, side by side."""
    codes = CODE[np.frombuffer(sequence.encode("ascii", "replace"), dtype=np.uint8)]
    parts = []
    for k in K:
        counts = np.zeros(4 ** k)
        if len(codes) >= k:
            windows = np.lib.stride_tricks.sliding_window_view(codes, k)
            windows = windows[(windows >= 0).all(axis=1)]
            # A k-mer's index is its codes read as a number in base 4.
            counts = np.bincount(windows @ 4 ** np.arange(k - 1, -1, -1),
                                 minlength=4 ** k)
        parts.append(counts / max(counts.sum(), 1))
    return np.concatenate(parts)


def main():
    if os.environ["ADAPTER_VARIANT"] != "default":
        sys.exit(f"unknown variant {os.environ['ADAPTER_VARIANT']}: only default")
    if os.environ["ADAPTER_LEVEL"] != "sequence":
        sys.exit(f"level {os.environ['ADAPTER_LEVEL']} is not supported: only sequence")

    ids, sequences = read_input(os.environ["ADAPTER_INPUT"])
    embedding = np.zeros((len(sequences), DIMENSIONS), dtype=np.float32)
    for i, sequence in enumerate(sequences):
        embedding[i] = frequencies(sequence)
    np.savez(Path(os.environ["ADAPTER_OUT"]) / "embeddings.npz",
             id=np.array(ids, dtype=str), embedding=embedding)


if __name__ == "__main__":
    main()
