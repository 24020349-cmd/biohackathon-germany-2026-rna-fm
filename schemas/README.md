# Schemas

`metadata.schema.json` is the collection metadata schema of
[`genomic-benchmarks-data`](https://github.com/genomic-benchmarks/genomic-benchmarks-data)
(`schema_version` 1.0), copied unchanged from its
`genomic-benchmarks-data/genomic_benchmarks_data/metadata/`. The extensions the
RNA tasks need are added here backward compatibly: every document that is
valid under 1.0 stays valid.

The other schemas are this repository's own:

- `model.schema.json`: `model.yaml` in each model adapter folder.
- `source.schema.json`: `source.json` in each dataset recipe folder.
