"""The report: joins the results.tsv files that the diagnostics wrote into one
results.tsv. Run it from the repository root:

    uv run python -m shared.report [results.tsv ...] [--out PATH]

Without files, it joins every results.tsv under results/ in the data root, in
path order. It writes report/results.tsv under the data root, or to --out.

Not yet: the per-(model, dataset) report, and marking the results that come
from uncommitted changes.
"""

import argparse
import csv
import sys
from pathlib import Path

from shared.data import data_root
from shared.probe import COLUMNS, write_results


def join_results(paths, out):
    """Writes the rows of the results.tsv files at paths, in that order, to out."""
    rows = []
    for path in paths:
        with open(path, newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            if tuple(reader.fieldnames or ()) != COLUMNS:
                sys.exit(f"{path}: the columns differ from those in diagnostics/PROBE.md")
            rows += reader
    out.parent.mkdir(parents=True, exist_ok=True)
    partial = out.with_name(out.name + ".part")
    write_results(partial, rows)
    partial.replace(out)


def main():
    parser = argparse.ArgumentParser(description="Join the diagnostics' results.tsv files.")
    parser.add_argument("paths", nargs="*", type=Path,
                        help="the files to join; all under results/ in the data root if none")
    parser.add_argument("--out", type=Path, help="default: report/results.tsv in the data root")
    args = parser.parse_args()
    # results/<diagnostic>/<model>/<variant>/<collection>/<dataset>/results.tsv
    paths = args.paths or sorted((data_root() / "results").glob("*/*/*/*/*/results.tsv"))
    if not paths:
        sys.exit(f"there is no results.tsv under {data_root() / 'results'}")
    out = args.out or data_root() / "report" / "results.tsv"
    join_results(paths, out)
    print(f"wrote {out}: {len(paths)} results.tsv files")


if __name__ == "__main__":
    main()
