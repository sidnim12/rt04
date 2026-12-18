"""Export the team blend's scenario totals from an rt04 Test checkout."""
import importlib
import os
from pathlib import Path
import sys
from unittest.mock import patch

import pandas as pd

destination = Path(sys.argv[2]).resolve()
os.chdir(sys.argv[1])
sys.path.insert(0, str(Path.cwd()))
from research.src import accuracy_buyers, data

original_export = accuracy_buyers.export

def export_totals(out, products, historical, draws, raw, evidence, regions, clusters):
    original_export(out, products, historical, draws, raw, evidence, regions, clusters)
    # Keep full precision so the buyer app uses the same empirical distribution.
    totals = pd.DataFrame(draws.sum(axis=2), index=products.index)
    totals.columns = [f"scenario_{index + 1}" for index in range(totals.shape[1])]
    totals.to_csv(destination, index_label="sku_id")

replay = data.OUT / 'local' / 'purchase_replay'
replay.mkdir(parents=True, exist_ok=True)
with patch.object(data, 'OUT', replay), patch.object(
    accuracy_buyers, "export", export_totals
):
    importlib.import_module("research.src.accuracy_ensemble")
