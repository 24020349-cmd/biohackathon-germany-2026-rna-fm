# RNA-FM

## Source

- Paper: https://doi.org/10.1101/2022.08.06.503062
- Code: https://github.com/ml4bio/RNA-FM
- Weights: https://huggingface.co/cuhkaih/rnafm/tree/main (commit hash: 91d4a46d28d8054a7b429955e8fc0c253ba0afd6)

## Weight license

[Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0), as declared by the
Hugging Face weights repository [cuhkaih/rnafm](https://huggingface.co/cuhkaih/rnafm). It allows commercial use.

The upstream [GitHub README](https://github.com/ml4bio/RNA-FM) lists MIT for the
weights instead. This conflict is not resolved; both licenses allow commercial use.
The code (`rna-fm`, https://github.com/ml4bio/RNA-FM) is
[MIT](https://github.com/ml4bio/RNA-FM/blob/main/LICENSE).

## Input requirements

- Alphabet: A, C, G, U, the IUPAC ambiguity codes (R, Y, K, M, S, W, B, D, H, V, N) and `-`. The adapter uppercases sequences and converts T to U.
- Maximum length: 1022 nt (1024 positions, including `[CLS]` and `[EOS]`). The adapter stops with an error for longer sequences.
- Tokenization: single nucleotides. The authors' batch converter adds `[CLS]` at the start and `[EOS]` at the end; the adapter drops both from the output.
- Per-nucleotide output: yes. One token per nucleotide, so after dropping `[CLS]` (first token), `[EOS]` and padding, row i of the output is nucleotide i.

## Environment

Create the environment with `uv run --project models/rna_fm`.

On CPU, embedding 8 sequences of 1022 nt (the longest possible, at the default
batch size) peaks at about 2.2 GB of RAM and takes about 10 s, including loading
the model (measured with `/usr/bin/time -v` on a 28-core VM). 
GPU memory was not measured.

`RNA_FM_BATCH_SIZE` (default 8) sets how many sequences run at once. Raise it
on a GPU for speed; it does not change the embeddings.

torch comes from the CPU-only PyTorch index, because the development VM has no
GPU. For GPU runs, switch the index to cu126 as in `models/structrfm`.

## Embeddings

- **default**: available at `sequence` and `nucleotide` level.
  - Layer: the last transformer layer (12 of 12), 640 dimensions.
  - Special tokens: the authors' batch converter adds `[CLS]` at the start and
    `[EOS]` at the end, and pads shorter sequences in a batch. The adapter
    drops all three, keeping only the nucleotide positions.
  - Sequence level: the mean of the nucleotide vectors (float32). The authors
    also average RNA-FM embeddings over the sequence in the paper (RNA Atlas)
    and in their tutorials; unlike the tutorials, the mean here leaves out
    `[CLS]`, `[EOS]` and padding.
  - Nucleotide level: one vector per nucleotide (float16). Each nucleotide is
    one token, so row *i* is nucleotide *i*.
  - Long sequences: up to 1022 nt (1024 positions including `[CLS]` and `[EOS]`;
    checked: 1022 nt runs, 1023 nt fails). The adapter stops with an error for
    longer sequences; it neither truncates nor chunks.