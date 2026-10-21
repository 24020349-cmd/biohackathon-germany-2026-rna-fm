"""The k-mer control's label probe on the RNA datasets of genomic-benchmarks-data
(molecular_level RNA): the shared code's first run on released data, and the
score that k-mer composition alone reaches on each dataset. Run it from the
repository root:

    uv run python -m explorations.kmer_corpus.run

It embeds each dataset with shared.embed, probes its label as the smoke test
does, and writes results.tsv next to this file after each dataset. It drops
the rows without a label, and says how many.
"""

import subprocess
import sys
from pathlib import Path

import genomic_benchmarks_data

from shared.cache import load_embeddings
from shared.data import ROOT, get_dataset_info
from shared.probe import LABEL_KINDS, probe, result_rows, write_results
from shared.split_hash import split_hash

MODEL = "kmer"
OUT = Path(__file__).with_name("results.tsv")
# Too large for this run: 2.5 million train rows with two sequence columns.
SKIP = {("miRBench", "AGO2_eCLIP_Manakov2022")}


def label_probe(collection, dataset):
    """Embeds the dataset and probes its label. Returns the rows of results.tsv."""
    info = get_dataset_info(collection, dataset)
    subprocess.run([sys.executable, "-m", "shared.embed", MODEL, collection, dataset],
                   cwd=ROOT, check=True)
    tables, splits = {}, {}
    for split in ("train", "val", "test"):
        if split in info["splits"]:
            tables[split], embeddings = load_embeddings(MODEL, "default", collection,
                                                        dataset, split)
            # A row without a label can't fit or score a probe.
            labelled = tables[split][info["label_col"]].notna().to_numpy()
            if not labelled.all():
                print(f"dropped {(~labelled).sum()} rows without a label: "
                      f"{collection} {dataset} {split}")
            splits[split] = (embeddings[labelled],
                             tables[split][info["label_col"]].to_numpy()[labelled])
    result = probe(LABEL_KINDS[info["task_type"]], splits["train"], splits.get("val"),
                   splits["test"])
    return result_rows(
        result, diagnostic="residual", collection=collection, dataset=dataset,
        split_hash=split_hash(tables["test"], info["seq_col"]), model=MODEL,
        variant="default", target="label", quantity="score")


def main():
    rows = []
    for collection, datasets in genomic_benchmarks_data.list_datasets(
            molecular_level="RNA").items():
        for dataset in datasets:
            splits = get_dataset_info(collection, dataset)["splits"]
            if (collection, dataset) in SKIP or "train" not in splits:
                print(f"skipped: {collection} {dataset}")
                continue
            rows += label_probe(collection, dataset)
            write_results(OUT, rows)


if __name__ == "__main__":
    main()
