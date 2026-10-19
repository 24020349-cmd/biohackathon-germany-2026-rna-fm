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
"""
