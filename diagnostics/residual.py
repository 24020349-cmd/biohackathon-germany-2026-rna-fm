"""Residual signal, as diagnostics/README.md says. Run it from the repository
root, after shared.embed has embedded the dataset:

    uv run python -m diagnostics.residual <model> <collection> <dataset>

It fits the label probe on the cached embeddings, on the QC-feature baseline
(shared/qc_features.py) and on both side by side. It writes the model's score,
score_joint, gain and gain_joint to results/residual/<model>/<variant>/
<collection>/<dataset>/ under the data root, and the baseline's score to
results/residual/qc_features/default/<collection>/<dataset>/, so that the
report holds it once however many models ran. Each folder gets results.tsv
and run.json. With qc_features as the model, it writes the baseline alone, and
needs no embeddings.

A new run replaces the folder; a run that crashes leaves the old one. It drops
the rows without a label, and says how many.
"""

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

from shared.cache import load_embeddings
from shared.data import data_root, get_dataset_info, load_dataset
from shared.embed import git, now
from shared.probe import LABEL_KINDS, difference_rows, probe, result_rows, write_results
from shared.qc_features import qc_features
from shared.split_hash import split_hash

DIAGNOSTIC = "residual"
BASELINE = "qc_features"
BASELINE_VARIANT = "default"


def results_dir(model, variant, collection, dataset):
    """The folder of one run's results under the data root."""
    return data_root() / "results" / DIAGNOSTIC / model / variant / collection / dataset


def load_splits(model, variant, collection, dataset):
    """The dataset's info, the split_hash of its test split, and for each
    split its rows with a label and their embeddings (no embeddings for the
    baseline alone)."""
    info = get_dataset_info(collection, dataset)
    if not {"train", "test"} <= set(info["splits"]):
        sys.exit(f"{collection} {dataset} has no train or no test split")
    tables, embeddings = {}, {}
    for split in ("train", "val", "test"):
        if split not in info["splits"]:
            continue
        if model == BASELINE:
            rows = load_dataset(collection, dataset, split)
        else:
            rows, embeddings[split] = load_embeddings(model, variant, collection,
                                                      dataset, split)
        if split == "test":
            test_hash = split_hash(rows, info["seq_col"])
        # A row without a label can't fit or score a probe.
        labelled = rows[info["label_col"]].notna().to_numpy()
        if not labelled.all():
            print(f"dropped {(~labelled).sum()} rows without a label: "
                  f"{collection} {dataset} {split}")
        tables[split] = rows[labelled].reset_index(drop=True)
        if split in embeddings:
            embeddings[split] = embeddings[split][labelled]
    return info, test_hash, tables, embeddings


def label_probes(model, variant, collection, dataset):
    """Probes the dataset's label on the embeddings, on the QC features and on
    both. Returns the rows of the model's results.tsv (none for the baseline
    alone) and of the baseline's."""
    info, test_hash, tables, embeddings = load_splits(model, variant, collection, dataset)
    kind = LABEL_KINDS[info["task_type"]]
    labels = {split: rows[info["label_col"]].to_numpy() for split, rows in tables.items()}

    def fitted(features):
        splits = {split: (features[split], labels[split]) for split in tables}
        return probe(kind, splits["train"], splits.get("val"), splits["test"])

    columns = {"diagnostic": DIAGNOSTIC, "collection": collection, "dataset": dataset,
               "split_hash": test_hash, "target": "label"}
    qc = qc_features(tables, info["seq_col"])
    baseline = fitted(qc)
    baseline_rows = result_rows(baseline, **columns, model=BASELINE,
                                variant=BASELINE_VARIANT, quantity="score")
    if model == BASELINE:
        return [], baseline_rows

    own = fitted(embeddings)
    joint = fitted({split: np.hstack([embeddings[split], qc[split]]) for split in tables})
    columns.update(model=model, variant=variant)
    rows = (result_rows(own, **columns, quantity="score")
            + result_rows(joint, **columns, quantity="score_joint")
            + difference_rows(own, baseline, **columns, quantity="gain")
            + difference_rows(joint, baseline, **columns, quantity="gain_joint"))
    return rows, baseline_rows


def write_run(folder, run, rows):
    """Writes run.json and results.tsv to folder, which becomes the folder only
    once they are complete."""
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{folder.name}.", dir=folder.parent) as work:
        out = Path(work) / "out"
        out.mkdir()
        (out / "run.json").write_text(json.dumps(run, indent=2) + "\n")
        write_results(out / "results.tsv", rows)
        if folder.exists():
            shutil.rmtree(folder)
        out.rename(folder)
    print(f"wrote {folder / 'results.tsv'}")


def main():
    parser = argparse.ArgumentParser(
        description="Residual signal: label probes on one model's embeddings, on the "
                    "QC-feature baseline and on both.")
    parser.add_argument("model", help=f"the adapter's folder in models/, or {BASELINE}")
    parser.add_argument("collection")
    parser.add_argument("dataset")
    parser.add_argument("--variant", default="default")
    args = parser.parse_args()
    if args.model == BASELINE and args.variant != BASELINE_VARIANT:
        sys.exit(f"{BASELINE} has one variant, {BASELINE_VARIANT}")

    started = now()
    rows, baseline_rows = label_probes(args.model, args.variant, args.collection,
                                       args.dataset)
    run = {"diagnostic": DIAGNOSTIC, "model": args.model, "variant": args.variant,
           "collection": args.collection, "dataset": args.dataset,
           "commit": git("rev-parse", "HEAD"),
           "uncommitted_changes": bool(git("status", "--porcelain")),
           "started": started, "ended": now()}
    if rows:
        write_run(results_dir(args.model, args.variant, args.collection, args.dataset),
                  run, rows)
    write_run(results_dir(BASELINE, BASELINE_VARIANT, args.collection, args.dataset),
              {**run, "model": BASELINE, "variant": BASELINE_VARIANT}, baseline_rows)


if __name__ == "__main__":
    main()
