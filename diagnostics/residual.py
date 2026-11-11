"""Residual signal, as diagnostics/README.md says. Run it from the repository
root, after shared.embed has embedded the dataset:

    uv run python -m diagnostics.residual <model> <collection> <dataset>

It fits the label probe on the cached embeddings, and writes results.tsv and
run.json to results/residual/<model>/<variant>/<collection>/<dataset>/ under
the data root. A new run replaces the folder; a run that crashes leaves the
old one. It drops the rows without a label, and says how many.

Not yet: the QC-feature baseline, and so score_joint, gain and gain_joint. It
writes only the embedding's score.
"""

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

from shared.cache import load_embeddings
from shared.data import data_root, get_dataset_info
from shared.embed import git, now
from shared.probe import LABEL_KINDS, probe, result_rows, write_results
from shared.split_hash import split_hash

DIAGNOSTIC = "residual"


def results_dir(model, variant, collection, dataset):
    """The folder of one run's results under the data root."""
    return data_root() / "results" / DIAGNOSTIC / model / variant / collection / dataset


def label_probe(model, variant, collection, dataset):
    """Probes the dataset's label on the cached embeddings. Returns the rows of
    results.tsv."""
    info = get_dataset_info(collection, dataset)
    if not {"train", "test"} <= set(info["splits"]):
        sys.exit(f"{collection} {dataset} has no train or no test split")
    tables, splits = {}, {}
    for split in ("train", "val", "test"):
        if split in info["splits"]:
            tables[split], embeddings = load_embeddings(model, variant, collection,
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
        result, diagnostic=DIAGNOSTIC, collection=collection, dataset=dataset,
        split_hash=split_hash(tables["test"], info["seq_col"]), model=model,
        variant=variant, target="label", quantity="score")


def main():
    parser = argparse.ArgumentParser(
        description="Residual signal: the label probe on one model's embeddings.")
    parser.add_argument("model", help="the adapter's folder in models/")
    parser.add_argument("collection")
    parser.add_argument("dataset")
    parser.add_argument("--variant", default="default")
    args = parser.parse_args()

    started = now()
    rows = label_probe(args.model, args.variant, args.collection, args.dataset)
    run = {"diagnostic": DIAGNOSTIC, "model": args.model, "variant": args.variant,
           "collection": args.collection, "dataset": args.dataset,
           "commit": git("rev-parse", "HEAD"),
           "uncommitted_changes": bool(git("status", "--porcelain")),
           "started": started, "ended": now()}

    folder = results_dir(args.model, args.variant, args.collection, args.dataset)
    folder.parent.mkdir(parents=True, exist_ok=True)
    # The results become the folder only once they are complete.
    with tempfile.TemporaryDirectory(prefix=f".{args.dataset}.", dir=folder.parent) as work:
        out = Path(work) / "out"
        out.mkdir()
        (out / "run.json").write_text(json.dumps(run, indent=2) + "\n")
        write_results(out / "results.tsv", rows)
        if folder.exists():
            shutil.rmtree(folder)
        out.rename(folder)
    print(f"wrote {folder / 'results.tsv'}")


if __name__ == "__main__":
    main()
