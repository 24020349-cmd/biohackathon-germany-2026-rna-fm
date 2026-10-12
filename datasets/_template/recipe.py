"""Recipe for <dataset_name>.

Downloads the upstream data, turns it into the task, and writes one file per
split listed in dataset.json.

Keep the output model-agnostic: keep the upstream alphabet, and don't truncate,
pad or tokenize. That is the model adapters' job.

Write the sequence and label columns under the names dataset.json gives them.
The build step adds the `id` and `row_index` columns, the checksums and the
split statistics, so don't write those here.
"""
