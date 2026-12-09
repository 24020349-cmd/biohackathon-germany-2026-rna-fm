"""Adapter for structRFM.

Everything specific to this model happens here and nowhere else: converting U/T
to the model's alphabet, handling sequences longer than its context window
(truncation or chunking), tokenization, and mapping tokens back to nucleotides.

It reads the sequences in ADAPTER_INPUT and writes embeddings.npz to ADAPTER_OUT,
as the contract in models/README.md says.
"""

import os
import re
import sys
import numpy as np
import numpy.ma as ma
import pandas as pd

from pathlib import Path


def clean_sequence(sequence: str) -> str:
    """The sequence in the model's alphabet: upper case, T as U, and every other
    letter or symbol (X in PDB sequences, say) as N. The length is unchanged."""
    return re.sub("[^ACGUN]", "N", sequence.upper().replace("T", "U"))


def compute_embeddings(sequences: list[str]) -> np.ndarray:
    # Imported here, so that clean_sequence can be tested without torch.
    import torch
    from torch.utils.data import DataLoader, StackDataset
    from transformers import AutoModel, AutoTokenizer

    model_path = "heqin-zhu/structRFM"
    revision = "5fca714bd82815c65a83d12d008a7b217ae57224"

    model = AutoModel.from_pretrained(model_path, revision=revision)
    tokenizer = AutoTokenizer.from_pretrained(model_path, revision=revision)

    model.eval()
    model.to(os.environ["ADAPTER_DEVICE"])

    sequences = [f'[CLS]{sequence}[SEP]' for sequence in sequences]

    inputs = tokenizer(sequences, add_special_tokens=True, max_length=514,
                       padding="max_length", truncation=True, return_tensors="pt")

    dataset = StackDataset(**inputs)

    data_loader = DataLoader(dataset, batch_size=96, shuffle=False)

    embeddings = []

    with torch.no_grad():
        for data in data_loader:
            data = {k: v.to(os.environ["ADAPTER_DEVICE"]) for k, v in data.items()}

            outputs = model(**data)

            # Shape: (batch_size, 514, 768)
            emb = outputs["last_hidden_state"].cpu().numpy()

            if os.environ["ADAPTER_LEVEL"] == "sequence":
                if os.environ["ADAPTER_VARIANT"] == "default":
                    # CLS token, shape: (batch_size, 768)
                    embeddings.append(emb[:, 0].astype(np.float32))
                elif os.environ["ADAPTER_VARIANT"] == "mean":
                    mask = np.isin(data['input_ids'].cpu().numpy(),
                                   [tokenizer.vocab['[CLS]'], tokenizer.vocab['[SEP]'], tokenizer.vocab['[PAD]']])

                    values = ma.masked_where(np.repeat(mask[:, :, None], 768, axis=2), emb).mean(axis=1)

                    assert not values.mask.any()

                    # Mean of the nucleotide tokens, shape: (batch_size, 768)
                    embeddings.append(values.data.astype(np.float32))
            elif os.environ["ADAPTER_LEVEL"] == "nucleotide":
                # Sequence tokens, shape: (batch_size, 512, 768)
                embeddings.append(emb[:, 1:-1].astype(np.float16))

    # Shape: (num_sequences, 768) if ADAPTER_LEVEL == sequence or (num_sequences, 512, 768) if ADAPTER_LEVEL == nucleotide
    embeddings = np.concatenate(embeddings, axis=0)

    return embeddings


def main() -> None:
    if os.environ["ADAPTER_LEVEL"] not in ["sequence", "nucleotide"]:
        sys.exit(f"Level {os.environ['ADAPTER_LEVEL']} is not supported: Only sequence and nucleotide")

    if os.environ["ADAPTER_LEVEL"] == "sequence" and os.environ["ADAPTER_VARIANT"] not in ["default", "mean"]:
        sys.exit(f"Unknown variant {os.environ['ADAPTER_VARIANT']} for sequence level: Only default and mean")
    elif os.environ["ADAPTER_LEVEL"] == "nucleotide" and os.environ["ADAPTER_VARIANT"] != "default":
        sys.exit(f"Unknown variant {os.environ['ADAPTER_VARIANT']} for nucleotide level: Only default")

    # Read the input file
    df = pd.read_csv(os.environ["ADAPTER_INPUT"], sep="\t", header=0, dtype={"id": "string", "sequence": "string"})

    # Upper case, T as U, and any other letter or symbol as N (the tokenizer
    # would map it to [UNK]); the lengths, and so the offsets, stay the same
    df["sequence"] = df["sequence"].map(clean_sequence)
    sequences = df["sequence"].tolist()

    sequence_lengths = df["sequence"].str.len().to_numpy()

    if sequence_lengths.max() > 512:
        sys.exit("Please provide sequences of length <= 512 nt.")

    # Compute the embeddings with structRFM
    embedding = compute_embeddings(sequences)

    # Write the embeddings to the output file
    if os.environ["ADAPTER_LEVEL"] == "sequence":
        np.savez(Path(os.environ["ADAPTER_OUT"]) / "embeddings.npz",
                 id=df["id"].to_numpy(dtype=str), embedding=embedding)
    elif os.environ["ADAPTER_LEVEL"] == "nucleotide":
        offset = np.zeros(df.shape[0] + 1, dtype=np.int64)
        offset[1:] = np.cumsum(sequence_lengths)

        nucleotide_embeddings = np.zeros((sequence_lengths.sum(), 768), dtype=np.float16)

        for i in range(df.shape[0]):
            nucleotide_embeddings[offset[i]:offset[i + 1]] = embedding[i, :sequence_lengths[i]]

        np.savez(Path(os.environ["ADAPTER_OUT"]) / "embeddings.npz",
                 id=df["id"].to_numpy(dtype=str), embedding=nucleotide_embeddings, offset=offset)


if __name__ == "__main__":
    main()
