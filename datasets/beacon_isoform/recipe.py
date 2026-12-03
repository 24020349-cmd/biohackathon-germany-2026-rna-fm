"""Recipe for beacon_isoform.

dual function
1)
builds BEACON Isoform dataset through `uv run python -m shared.build beacon_isoform`

2)
`uv run python -m datasets.beacon_isoform.recipe`
- creates dataset.json and source.json according to CONTRIBUTION.md
- self building: data download utilizing genomic-benchmarks-data and sha256 hash sum
- project structure test
- QC via gb-qc/mmseqs and report archiving
"""

from pathlib import Path, PurePath
from urllib.parse import urlparse
from datetime import date, datetime, UTC
from shared.data import ROOT, data_root
import json
import genomic_benchmarks_data as gbd
import os
import shutil
import subprocess
import sys

COLLECTION = "BEACON"
DATASET = "Isoform"
SPLITS = ("train", "val", "test")

def build(raw_dir):
    return {
        split: gbd.load_dataset(COLLECTION, DATASET, split)
        .drop(columns=["id", "row_index"], errors="ignore")
        # .rename(columns={"seq": "sequence", "proximal_isoform_proportion": "label"})  - if renamed here, needs to be ranamed in dataset.json as well
        for split in SPLITS
    }

def main():
    dir = Path(__file__).parent
    name = dir.name
    collection = gbd.load_metadata()[COLLECTION]
    datasets = collection["datasets"]
    entry = next(d for d in datasets if d["dataset_name"] == DATASET)
    entry["dataset_name"] = name
    entry.update(
        {
            "licence": collection["licence"]
        }
    )
    meta = entry.pop("split_metadata")
    sources = [
        {
            "file": PurePath(urlparse(split["dataset_url"]).path).name,
            "url": split["dataset_url"],
            "sha256": split["sha256"],
            "accessed": date.today().isoformat()
        }
        for split in meta.values()
    ]
    (dir / "dataset.json").write_text(json.dumps(entry, indent=4) + "\n", encoding="utf-8")
    (dir / "source.json").write_text(json.dumps(sources, indent=4) + "\n", encoding="utf-8")

    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "MPLBACKEND": "Agg"}

    result = subprocess.run([sys.executable, "-m", "shared.build", name], cwd=ROOT, env=env, check=False)
    if result.returncode:
        raise SystemExit(f"Build failed")

    result = subprocess.run([sys.executable, "-m", "shared.check_structure"], cwd=ROOT, env=env, check=False)
    if result.returncode:
        raise SystemExit(f"Project structure is corrupted")

    qc = shutil.which("gb-qc", path=env["PATH"])
    mmseqs = shutil.which("mmseqs", path=env["PATH"])
    if not qc or not mmseqs:
        raise SystemExit("gb-qc and or mmseqs binaries not found - see CONTRIBUTING.md")

    out = data_root() / "qc" / name
    out.mkdir(parents=True, exist_ok=True)

    collection = json.loads((ROOT / "datasets/collection.json").read_text())["collection"]
    paths = {split: data_root() / collection / f"{name}_{split}.csv.gz" for split in entry["splits"]}
    commands = {}
    class_command = [
        "gb-qc", "evaluate-classes",
        "--out-folder", str(out),
        "--label-column", entry["label_col"],
        "--sequence-column", entry["seq_col"][0]
    ]
    for path in paths.values():
        class_command.extend(["--input", str(path)])
    if entry["task_type"] == "Regression":
        class_command.append("--regression")

    commands["classes"] = class_command
    comparisons = [("train", "test"), ("train", "val"), ("val", "test")]

    for first, second in comparisons:
        if first in paths and second in paths:
            commands[f"{first}_vs_{second}"] = [
                "gb-qc", "evaluate-splits",
                "--out-folder", str(out),
                "--sequence-column", entry["seq_col"][0],
                "--train-input", str(paths[first]),
                "--test-input", str(paths[second]),
                "--threads", str(os.cpu_count()),
                "--split-memory-limit", "16G"
            ]

    manifest = {
        "dataset": name, "started_utc": datetime.now(UTC).isoformat(),
        "mmseqs_version": subprocess.run([mmseqs, "version"], capture_output=True, text=True, check=True).stdout.strip(),
        "commands": commands, "completed": []
    }
    manifest_path = out / "commands.json"
    manifest_path.write_text(json.dumps(manifest, indent=4) + "\n")

    for step, command in commands.items():
        log = out / f"{step}.log"
        print(f"Running {name}: {step}; log: {log}", flush=True)
        print(f"Command: {command}", flush=True)
        with log.open("w") as handle:
            # result = subprocess.run(command, cwd=ROOT, env=env, stdout=handle, stderr=subprocess.STDOUT, check=False)
            # if result.returncode:
            #     raise SystemExit(f"QC failed at {step}; see {log}")
            process = subprocess.Popen(
                command, cwd=ROOT, env=env,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1
            )
            for line in process.stdout:
                handle.write(line)
                print(line, end="", flush=True)
            if process.wait():
                raise SystemExit(f"QC failed at {step}; see {log}")

            manifest["completed"].append(step)
            manifest_path.write_text(json.dumps(manifest, indent=4) + "\n")
        manifest["ended_utc"] = datetime.now(UTC).isoformat()
        manifest_path.write_text(json.dumps(manifest, indent=4) + "\n")
        print(f"QC completed: {out}", flush=True)

    print(f"Archiving QC as {ROOT / 'data' / 'qc' / (name + '.zip')}", flush=True)
    result = subprocess.run([
            "zip", "-r", name + ".zip", name
        ], cwd=ROOT / "data" / "qc", env=env, check=False)
    if result.returncode:
        raise SystemExit(f"Compression failed")

if __name__ == "__main__":
  main()