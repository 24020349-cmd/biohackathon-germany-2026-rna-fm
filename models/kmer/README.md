# k-mer frequencies

A control with no model: every diagnostic runs on it next to the models, as
[`diagnostics/PROBE.md`](../../diagnostics/PROBE.md#controls) says. A model
that scores no better than k-mer frequencies has learned nothing a probe can
use beyond them.

## Source

- Paper: none
- Code: [`adapter.py`](adapter.py)
- Weights: none

## Weight license

None: there are no weights.

## Input requirements

- Alphabet: U and T are the same nucleotide, and case is ignored. A k-mer with
  any other symbol, such as N, is not counted.
- Maximum length: none. Nothing is truncated.
- Tokenization: overlapping k-mers, for k = 1 to 4.
- Per-nucleotide output: no. The adapter runs at `sequence` level only.

## Environment

numpy only, on the CPU, no GPU. `uv run --project models/kmer` creates it
from `uv.lock`. It embeds 2,000 sequences of 100 to 300 nucleotides in under a
second.

## Embeddings

- **`default`**: the frequency of each k-mer, for k = 1 to 4, side by side:
  4 + 16 + 64 + 256 = 340 dimensions. The frequencies of one k add up to 1,
  so the embedding doesn't say how long the sequence is. Within one k, the
  k-mers are in alphabetical order (A, C, G, U), the first nucleotide changing
  slowest: A, C, G, U, then AA, AC, …, UU, then AAA, …. A sequence with no
  k-mer of some k (shorter than k, or all N) gets zeros for that k.
