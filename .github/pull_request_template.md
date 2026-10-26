Closes #

<!-- What this adds or changes, in one or two sentences. -->

## Checklist

Tick what applies and delete the rest. CI checks the folder structure and runs
the smoke test; these are the things it can't see.

- [ ] `uv run python -m shared.check_structure` passes
- [ ] No code copied from AGPL-licensed projects (mRNABench, MultiMolecule)

Dataset recipe:

- [ ] `uv run python -m shared.build <dataset_name>` builds every split from a fresh download (an empty `raw/<dataset_name>/` folder; a file that `note` in `source.json` says to get by hand, got as the note says)
- [ ] `source.json` lists every file the recipe reads
- [ ] The gb-qc report (`evaluate-classes` and `evaluate-splits`) is attached as a zip, from the build that wrote `split_hashes.json`
- [ ] Each check that the gb-qc report flags as Fail is in "Known confounders" in the README
- [ ] `licence` in `dataset.json` says where the license was read, and `note` gives the evidence
- [ ] No `TODO` left in the recipe folder: the ones that wait on someone else are comments in the issue

Model adapter:

- [ ] The adapter ran by hand at each level the model supports, and `embeddings.npz` matches the contract in `models/README.md`
- [ ] The README states the weight license and where to get the weights, and `adapter.py` pins their version
- [ ] `training_data` in `model.yaml` lists the corpora and benchmark datasets that the paper says the weights saw
