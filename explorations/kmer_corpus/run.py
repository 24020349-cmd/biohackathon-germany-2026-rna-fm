"""The k-mer control's label probe on the RNA datasets of genomic-benchmarks-data
(molecular_level RNA): the shared code's first run on released data, and the
score that k-mer composition alone reaches on each dataset. Run it from the
repository root:

    uv run python -m explorations.kmer_corpus.run

For each dataset it runs shared.embed and diagnostics.residual, and joins
their results into results.tsv next to this file after each dataset. The
residual diagnostic drops the rows without a label, and says how many.
"""

import subprocess
import sys
from pathlib import Path

import genomic_benchmarks_data

from diagnostics.residual import results_dir
from shared.data import ROOT, get_dataset_info
from shared.report import join_results

MODEL = "kmer"
VARIANT = "default"
OUT = Path(__file__).with_name("results.tsv")
# Too large for this run: 2.5 million train rows with two sequence columns.
SKIP = {("miRBench", "AGO2_eCLIP_Manakov2022")}


def main():
    paths = []
    for collection, datasets in genomic_benchmarks_data.list_datasets(
            molecular_level="RNA").items():
        for dataset in datasets:
            splits = get_dataset_info(collection, dataset)["splits"]
            if (collection, dataset) in SKIP or "train" not in splits:
                print(f"skipped: {collection} {dataset}")
                continue
            for stage in (["shared.embed", MODEL, collection, dataset],
                          ["diagnostics.residual", MODEL, collection, dataset]):
                subprocess.run([sys.executable, "-m", *stage], cwd=ROOT, check=True)
            paths.append(results_dir(MODEL, VARIANT, collection, dataset) / "results.tsv")
            join_results(paths, OUT)


if __name__ == "__main__":
    main()
