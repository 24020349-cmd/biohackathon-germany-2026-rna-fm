"""split_hash: SHA-256 over a split's sequence columns, in row order.

A row's id is its row number, so two builds of a dataset that differ give the
same id to different sequences. split_hash tells the builds apart. It hashes
the rows, not the file: the same rows give the same split_hash on every
machine, whichever library wrote and compressed the file. It leaves out the
labels, so a fix to a label doesn't make the cached embeddings of the split
stale. A download is checked by the SHA-256 of its file instead.

The definition: for each row, the sequence columns joined by U+001F, and each
row followed by U+001E, encoded as UTF-8. Don't change it: split_hashes.json
and the embedding cache hold values computed with it.
"""

import hashlib

FIELD_SEPARATOR = "\x1f"  # between the sequence columns of a row
ROW_SEPARATOR = "\x1e"  # after each row
BLOCK = 50_000  # rows hashed at a time, which doesn't change the hash


def split_hash(frame, seq_col):
    """The split_hash of the rows in frame. seq_col names the sequence columns,
    as dataset.json does: one name, or a list of names in their order."""
    columns = [seq_col] if isinstance(seq_col, str) else list(seq_col)
    missing = [column for column in columns if column not in frame.columns]
    if missing:
        raise ValueError(f"the split has no column {', '.join(missing)}")
    if frame[columns].isna().any().any():
        raise ValueError("a row of the split has no sequence")

    digest = hashlib.sha256()
    for start in range(0, len(frame), BLOCK):
        block = frame.iloc[start:start + BLOCK]
        joined = block[columns[0]].astype(str)
        for column in columns[1:]:
            joined = joined + FIELD_SEPARATOR + block[column].astype(str)
        digest.update((ROW_SEPARATOR.join(joined) + ROW_SEPARATOR).encode())
    return digest.hexdigest()
