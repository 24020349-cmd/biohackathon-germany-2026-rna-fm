import csv
import os
import numpy as np
import torch
from transformers import AutoModel

MODEL_ID = "FreakingPotato/RNAElectra"
REVISION = "c3eb14b572e7"
MAX_NT = 1024

# Exact manual vocabulary from FreakingPotato/RNAElectra vocab.json
TOKEN_MAP = {"A": 11, "C": 12, "G": 13, "T": 14}
CLS_ID = 2
UNK_ID = 1


def tokenize(seq: str) -> list[int]:
    clean = seq.upper().replace("U", "T")
    return [CLS_ID] + [TOKEN_MAP.get(ch, UNK_ID) for ch in clean]


def embed_chunk(model, ids: list[int], layer_idx: int, device: str) -> np.ndarray:
    input_ids = torch.tensor([ids], dtype=torch.long, device=device)
    attn_mask = torch.ones_like(input_ids)
    with torch.no_grad():
        out = model(input_ids=input_ids, attention_mask=attn_mask, output_hidden_states=True)
    # hidden_states[0] is token embeddings; 1..22 are the 22 ModernBERT encoder layers
    hidden = out.hidden_states[layer_idx][0, 1:, :]  # strip [CLS] at index 0 -> (L_chunk, 512)
    return hidden.cpu().numpy()


def main():
    in_path = os.environ["ADAPTER_INPUT"]
    out_dir = os.environ["ADAPTER_OUT"]
    variant = os.environ.get("ADAPTER_VARIANT", "default")
    level = os.environ.get("ADAPTER_LEVEL", "sequence")
    device = os.environ.get("ADAPTER_DEVICE", "cpu")

    layer_idx = -1 if variant == "default" else int(variant.split("_")[1])

    model = AutoModel.from_pretrained(MODEL_ID, revision=REVISION).to(device)
    model.eval()

    ids_list, seqs_list = [], []
    with open(in_path, newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            ids_list.append(row["id"])
            seqs_list.append(row["sequence"])

    id_arr = np.array(ids_list, dtype=str)

    if level == "sequence":
        seq_vecs = []
        for seq in seqs_list:
            if len(seq) == 0:
                seq_vecs.append(np.zeros(512, dtype=np.float32))
                continue
            toks = tokenize(seq[:MAX_NT])
            nt_emb = embed_chunk(model, toks, layer_idx, device)
            seq_vecs.append(nt_emb.mean(axis=0).astype(np.float32))
        emb_arr = np.vstack(seq_vecs) if seq_vecs else np.zeros((0, 512), dtype=np.float32)
        np.savez(os.path.join(out_dir, "embeddings.npz"), id=id_arr, embedding=emb_arr)

    elif level == "nucleotide":
        nt_chunks = []
        offsets = [0]
        for seq in seqs_list:
            if len(seq) == 0:
                offsets.append(offsets[-1])
                continue
            per_seq_vecs = []
            for start in range(0, len(seq), MAX_NT):
                subseq = seq[start : start + MAX_NT]
                toks = tokenize(subseq)
                per_seq_vecs.append(embed_chunk(model, toks, layer_idx, device))
            full_nt = np.vstack(per_seq_vecs).astype(np.float16)
            nt_chunks.append(full_nt)
            offsets.append(offsets[-1] + full_nt.shape[0])

        emb_arr = np.vstack(nt_chunks) if nt_chunks else np.zeros((0, 512), dtype=np.float16)
        offset_arr = np.array(offsets, dtype=np.int64)
        np.savez(
            os.path.join(out_dir, "embeddings.npz"),
            id=id_arr,
            embedding=emb_arr,
            offset=offset_arr,
        )
    else:
        raise ValueError(f"Unsupported ADAPTER_LEVEL: {level}")


if __name__ == "__main__":
    main()
