# <Model name>

## Source

- Paper: <DOI>
- Code: <URL>
- Weights: <URL, and the version or commit used>

## Weight license

<License name and URL, and whether it allows commercial use.>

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
