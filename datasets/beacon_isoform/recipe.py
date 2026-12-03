"""Recipe for <dataset_name>.

Define build(raw_dir). The build step calls it with the folder for this
dataset's downloads, and it returns one pandas DataFrame per split listed in
dataset.json:

    def build(raw_dir: Path) -> dict[str, pd.DataFrame]:
        ...
        return {"train": train, "val": val, "test": test}

- Read the files in source.json from raw_dir. The build step downloads them
  and checks their SHA-256 before it calls build(), so download nothing here.
  Keep intermediate files in raw_dir.
- Return the sequence and label columns under the names dataset.json gives
  them. Don't add `id` or `row_index`: the build step adds them, and writes the
  files.
- Be deterministic: the same downloads give the same rows in the same order.
  Fix the seed of a random split here.
- Keep the output model-agnostic: keep the upstream alphabet, and don't
  truncate, pad or tokenize. That is the model adapters' job.

See "Building a dataset" in datasets/README.md.

uv run python -m datasets.beacon_isoform.recipe
"""

from pathlib import Path, PurePath
from urllib.parse import urlparse
from datetime import date
import json
import genomic_benchmarks_data as gbd

COLLECTION = "BEACON"
DATASET = "Isoform"
SPLITS = ("train", "val", "test")

def build(raw_dir):
  return {
    split: gbd.load_dataset(COLLECTION, DATASET, split)
    .drop(columns=["id", "row_index"], errors="ignore")
    for split in SPLITS
  }

def main():
  dir = Path(__file__).parent
  collection = gbd.load_metadata()[COLLECTION]
  datasets = collection["datasets"]
  entry = next(d for d in datasets if d["dataset_name"] == DATASET)
  entry["dataset_name"] = dir.name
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

if __name__ == "__main__":
  main()