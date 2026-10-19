"""The end-to-end smoke test: the planted_gc dataset and the k-mer control,
through the build step, load_dataset, the embedding runner and a label probe,
to results.tsv. It uses a temporary data root, so it leaves data/ alone. Run it
from the repository root:

    uv run python -m shared.smoke_test
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from shared.cache import load_embeddings
from shared.data import ROOT, get_dataset_info
from shared.probe import LABEL_KINDS, probe, result_rows, write_results
from shared.split_hash import split_hash

DATASET = "planted_gc"
MODEL = "kmer"
# The k-mer control's AUROC for the label, from the dataset's README.
EXPECTED_AUROC = 0.93
TOLERANCE = 0.02


def main():
    collection = json.loads((ROOT / "datasets" / "collection.json").read_text())["collection"]
    with tempfile.TemporaryDirectory() as root:
        os.environ["HACKATHON_DATA"] = root
        for stage in (["shared.build", DATASET],
                      ["shared.embed", MODEL, collection, DATASET]):
            subprocess.run([sys.executable, "-m", *stage], cwd=ROOT, check=True)

        info = get_dataset_info(collection, DATASET)
        tables, splits = {}, {}
        for split in ("train", "val", "test"):
            tables[split], embeddings = load_embeddings(MODEL, "default", collection,
                                                        DATASET, split)
            splits[split] = (embeddings, tables[split][info["label_col"]].to_numpy())
        result = probe(LABEL_KINDS[info["task_type"]], splits["train"], splits["val"],
                       splits["test"])

        results = Path(root) / "results.tsv"
        write_results(results, result_rows(
            result, diagnostic="residual", collection=collection, dataset=DATASET,
            split_hash=split_hash(tables["test"], info["seq_col"]), model=MODEL,
            variant="default", target="label", quantity="score"))
        print(results.read_text(), end="")

    auroc = result["scores"]["auroc"][0]
    if abs(auroc - EXPECTED_AUROC) > TOLERANCE:
        sys.exit(f"smoke test failed: the AUROC is {auroc:.3f}, not {EXPECTED_AUROC}")
    print(f"smoke test passed: AUROC {auroc:.3f}")


if __name__ == "__main__":
    main()
