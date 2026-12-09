"""Adapter for PlantRNA-FM.

Everything specific to this model happens here and nowhere else: converting U/T
to the model's alphabet, handling sequences longer than its context window
(truncation or chunking), tokenization, and mapping tokens back to nucleotides.

The adapter runs in this folder's environment and imports nothing from the rest
of the repository. It reads the sequences in ADAPTER_INPUT and writes
embeddings.npz to ADAPTER_OUT, as the contract in models/README.md says.
"""
import csv
import os
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from transformers import EsmConfig, EsmModel, EsmTokenizer


MODEL_ID = "yangheng/PlantRNA-FM"
REVISION = "5e7baf4e9d884f7a3ff7385b6a90dd2f63c7b1e5"
MAX_NUCLEOTIDES = 1024  # 1026 tokens, including CLS and EOS.


def read_input() -> pd.DataFrame:
    """Read ADAPTER_INPUT as TSV, preserving strings and input row order.
    CSV parsing preserves IDs such as '001' and literal sequences such as 'NA'
    without numeric or missing-value inference.
    """
    input_path = os.environ.get("ADAPTER_INPUT")
    if not input_path:
        raise ValueError("ADAPTER_INPUT must point to a TSV file")

    rows = []
    with open(input_path, mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t", strict=True)
        columns = reader.fieldnames
        if columns is None or len(columns) != 2 or set(columns) != {"id", "sequence"}:
            raise ValueError("ADAPTER_INPUT must have exactly the columns 'id' and 'sequence'")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Invalid TSV record ending at line {reader.line_num}: expected two fields")
            if not row["id"]:
                raise ValueError(f"Empty id in TSV record ending at line {reader.line_num}")
            rows.append(row)

    return pd.DataFrame(rows, columns=["id", "sequence"], dtype=str)

def normalize_sequence(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with uppercase DNA sequences and unknown symbols as N.
    Each input character produces exactly one output character. IDs, row order
    and the original frame stay unchanged. Empty or non-string sequences are
    rejected with their row ID.
    """
    if not {"id", "sequence"}.issubset(df.columns):
        raise ValueError("Input must contain 'id' and 'sequence' columns")

    normalized = []
    for row_id, sequence in zip(df["id"], df["sequence"]):
        if not isinstance(row_id, str) or not row_id:
            raise ValueError(f"Expected a non-empty string id, got {row_id!r}")
        if not isinstance(sequence, str):
            raise TypeError(f"Sequence for id {row_id!r} must be a string, got {type(sequence).__name__}")
        if not sequence:
            raise ValueError(f"Empty sequence for id {row_id!r}")
        normalized.append("".join(
            base.upper() if base in "ACGTUNacgtun" else "N" for base in sequence
        ).replace("U", "T"))

    result = df.copy()
    result["sequence"] = normalized
    return result

def load_model(device: str) -> tuple[EsmModel, EsmTokenizer]:
    """Load the pinned encoder and tokenizer once, ready for inference.
    The checkpoint stores integer dropout values that Transformers 5 expects
    as floats. Only their numeric types are normalized; mask/token dropout
    settings and weights are preserved.
    """
    config_dict, _ = EsmConfig.get_config_dict(MODEL_ID, revision=REVISION)
    for field in ("hidden_dropout_prob", "attention_probs_dropout_prob"):
        value = config_dict.get(field)
        if type(value) is int:
            config_dict[field] = float(value)
    config = EsmConfig.from_dict(config_dict)
    tokenizer = EsmTokenizer.from_pretrained(MODEL_ID, revision=REVISION)
    model = EsmModel.from_pretrained(
        MODEL_ID, revision=REVISION, config=config, add_pooling_layer=False,
    )
    model.to(device=device, dtype=torch.float32).eval()
    return model, tokenizer


def embed_chunk(
    sequence: str, model: EsmModel, tokenizer: EsmTokenizer,
) -> np.ndarray:
    """Embed one normalized chunk as (nucleotides, dimensions), float32.
    No truncation: special tokens are removed using the tokenizer's mask,
    and the remaining number of tokens must match the input length.
    """
    if not 0 < len(sequence) <= MAX_NUCLEOTIDES:
        raise ValueError(f"A chunk must contain 1 to {MAX_NUCLEOTIDES} nucleotides")
    if set(sequence) - set("ACGTN"):
        raise ValueError("embed_chunk expects a normalized A/C/G/T/N sequence")

    encoded = tokenizer(
        sequence, return_special_tokens_mask=True, return_tensors="pt",
        truncation=False,
    )
    nucleotide_mask = encoded.pop("special_tokens_mask")[0].eq(0)
    nucleotide_mask &= encoded["attention_mask"][0].bool()
    if int(nucleotide_mask.sum()) != len(sequence):
        raise ValueError("Tokenizer must produce exactly one token per nucleotide")
    if encoded["input_ids"].shape[1] > model.config.max_position_embeddings:
        raise ValueError("Tokenized chunk exceeds the model's context length")

    inputs = {key: value.to(model.device) for key, value in encoded.items()}
    with torch.inference_mode():
        hidden = model(**inputs).last_hidden_state
        vectors = hidden[0, nucleotide_mask.to(model.device)]
        if not bool(torch.isfinite(vectors).all()):
            raise ValueError("Model produced NaN or Inf embeddings")
        return vectors.cpu().numpy().astype(np.float32, copy=False)


def embed_sequence(
    sequence: str, model: EsmModel, tokenizer: EsmTokenizer, level: str,
) -> np.ndarray:
    """Chunk a normalized sequence without overlap, retaining every base.

    Sequence pooling sums all nucleotide vectors, so a short final chunk gets
    its correct weight. Only one chunk is kept on the device at a time.
    """
    if level not in {"sequence", "nucleotide"}:
        raise ValueError(f"Unsupported embedding level: {level!r}")
    if not sequence:
        raise ValueError("Cannot embed an empty sequence")

    dimensions = model.config.hidden_size
    if level == "nucleotide":
        embedding = np.empty((len(sequence), dimensions), dtype=np.float16)
    else:
        total = np.zeros(dimensions, dtype=np.float64)

    for start in range(0, len(sequence), MAX_NUCLEOTIDES):
        chunk = sequence[start:start + MAX_NUCLEOTIDES]
        vectors = embed_chunk(chunk, model, tokenizer)
        if level == "nucleotide":
            embedding[start:start + len(chunk)] = vectors
        else:
            total += vectors.sum(axis=0, dtype=np.float64)

    if level == "sequence":
        return (total / len(sequence)).astype(np.float32)
    return embedding


def compute_embeddings(
    df: pd.DataFrame, model: EsmModel, tokenizer: EsmTokenizer, level: str,
) -> dict[str, np.ndarray]:
    """Build output arrays in input row order, including for an empty table."""
    if level not in {"sequence", "nucleotide"}:
        raise ValueError(f"Unsupported embedding level: {level!r}")

    arrays = {"id": df["id"].to_numpy(dtype=str)}
    dimensions = model.config.hidden_size
    if level == "sequence":
        embedding = np.empty((len(df), dimensions), dtype=np.float32)
    else:
        lengths = df["sequence"].str.len().to_numpy(dtype=np.int64)
        offset = np.concatenate([np.zeros(1, dtype=np.int64), np.cumsum(lengths)])
        arrays["offset"] = offset
        embedding = np.empty((int(offset[-1]), dimensions), dtype=np.float16)

    for i, sequence in enumerate(df["sequence"]):
        vectors = embed_sequence(sequence, model, tokenizer, level)
        if level == "sequence":
            embedding[i] = vectors
        else:
            embedding[offset[i]:offset[i + 1]] = vectors

    arrays["embedding"] = embedding
    return arrays


def save_embeddings(arrays: dict[str, np.ndarray], output_dir: Path) -> None:
    """Write the arrays required by the adapter contract, without pickle."""
    output_dir.mkdir(parents=True, exist_ok=True)
    np.savez(output_dir / "embeddings.npz", **arrays)


def main() -> None:
    variant = os.environ.get("ADAPTER_VARIANT", "default")
    level = os.environ.get("ADAPTER_LEVEL", "sequence")
    device = os.environ.get("ADAPTER_DEVICE", "cpu")
    if variant != "default":
        raise ValueError(f"Unknown variant {variant!r}: only 'default' is supported")
    if level not in {"sequence", "nucleotide"}:
        raise ValueError(f"Unsupported embedding level: {level!r}")
    output_dir = os.environ.get("ADAPTER_OUT")
    if not output_dir:
        raise ValueError("ADAPTER_OUT must point to an output folder")

    if device == "cpu":
        torch.set_num_threads(1)
    df = normalize_sequence(read_input())
    model, tokenizer = load_model(device)
    arrays = compute_embeddings(df, model, tokenizer, level)
    save_embeddings(arrays, Path(output_dir))


if __name__ == "__main__":
    main()
