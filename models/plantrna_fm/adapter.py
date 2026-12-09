"""Adapter for <model name>.

Everything specific to this model happens here and nowhere else: converting U/T
to the model's alphabet, handling sequences longer than its context window
(truncation or chunking), tokenization, and mapping tokens back to nucleotides.

The adapter runs in this folder's environment and imports nothing from the rest
of the repository. It reads the sequences in ADAPTER_INPUT and writes
embeddings.npz to ADAPTER_OUT, as the contract in models/README.md says.
"""
import os
import sys 
from pathlib import Path 

import numpy as np
import pandas as pd 
