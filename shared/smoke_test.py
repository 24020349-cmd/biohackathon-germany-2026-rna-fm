"""The end-to-end smoke test: the planted_gc dataset and the k-mer control,
through the build step, the embedding runner, the residual diagnostic's label
probe and the report, each as the command a participant runs. It uses a
temporary data root, so it leaves data/ alone. Run it from the repository root:

    uv run python -m shared.smoke_test
"""

import csv
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from shared.data import ROOT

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
                      ["shared.embed", MODEL, collection, DATASET],
                      ["diagnostics.residual", MODEL, collection, DATASET],
                      ["shared.report"]):
            subprocess.run([sys.executable, "-m", *stage], cwd=ROOT, check=True)

        report = Path(root) / "report" / "results.tsv"
        print(report.read_text(), end="")
        with open(report, newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))

    auroc = float(next(row["value"] for row in rows if row["metric"] == "auroc"))
    if abs(auroc - EXPECTED_AUROC) > TOLERANCE:
        sys.exit(f"smoke test failed: the AUROC is {auroc:.3f}, not {EXPECTED_AUROC}")
    print(f"smoke test passed: AUROC {auroc:.3f}")


if __name__ == "__main__":
    main()
