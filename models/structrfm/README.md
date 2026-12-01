# structRFM

## Source

- Paper: https://doi.org/10.1038/s41586-026-11210-2
- Code: https://github.com/heqin-zhu/structRFM
- Weights: https://huggingface.co/Taykhoom/structRFM/blob/main/model.safetensors
(commit hash: 5fca714bd82815c65a83d12d008a7b217ae57224)

## Weight license

[MIT license](https://github.com/heqin-zhu/structRFM/tree/master?tab=MIT-1-ov-file),
which allows for commercial use.

## Input requirements

- Alphabet: A, C, G, U and N
- Maximum length: 512 nt. At `sequence` level, the adapter truncates sequences exceeding the maximum length.
  At `nucleotide` level, the program will terminate if sequences are longer than 512 nt.
- Tokenization: Single nucleotides (special tokens, e.g. `[CLS]` and `[SEP]`, will be automatically added by the adapter).
- Per-nucleotide output: Yes, for sequences of length <= 512.

## Environment

Create the environment with `uv run --project models/structrfm`.
It takes around 700 MB of GPU memory.

## Embeddings

Either the CLS embedding per sequence at `sequence` level or one embedding per nucleotide at `nucleotide` level.
