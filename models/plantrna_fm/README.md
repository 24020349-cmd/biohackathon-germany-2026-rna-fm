# <Model name>

## Source

- Paper: https://doi.org/10.1038/s42256-024-00946-z
- Code: https://github.com/yangheng95/PlantRNA-FM
- Weights: https://huggingface.co/yangheng/PlantRNA-FM/tree/main (commit hash: 5e7baf4e9d884f7a3ff7385b6a90dd2f63c7b1e5)

## Weight license

MIT License (https://opensource.org/licenses/MIT, declared by the Hugging Face weights repository at https://huggingface.co/yangheng/PlantRNA-FM in `cardData` and in the `Copyright` section of the model card `README.md`; there is no standalone `LICENSE` file in the repository). It allows commercial use. (The accompanying paper is licensed under CC BY 4.0 at https://creativecommons.org/licenses/by/4.0/.)

## Input requirements

- Alphabet: <U or T; how other symbols such as N are handled>
- Maximum length: <in nucleotides, and whether the adapter truncates or chunks>
- Tokenization: <single nucleotide, k-mer or BPE>
- Per-nucleotide output: <yes or no, and how tokens map back to nucleotides>

## Environment

<How to create it, and the GPU memory it needs.>

## Embeddings

<The variants in model.yaml, `default` first. For each: the layer, how token
vectors are pooled, how sequences longer than the context are handled, and at
nucleotide level how tokens map back to nucleotides. For a variant other than
`default`, what it changes and why.>
