"""Fit the separate season-by-subcategory candidate and verify its archived forecast."""
import hashlib
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from research.src.data import ROOT
from research.src.score import frame
from research.src.uncertainty import bands

REFERENCE = "29457cf177fdc0adcdc6fb81f5658bfb782a73b55ed64ffef8e8491eb68216db"
MODEL = ROOT / "models/season_sub"


def train():
    from .inference import Model

    for line in (ROOT / "research/outputs/inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Organizer fingerprint mismatch: {name}")
    if MODEL.exists():
        raise FileExistsError(MODEL)
    path = ROOT / "research/improvement_v2/experiments/V2-P06-002/build_snapshot.py"
    spec = importlib.util.spec_from_file_location("season_builder", path)
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    runner = builder.load_runner()
    ctx = runner.Context(builder.Unlimited())
    arm = runner.spec_of("season_sub")
    donors, raw, _ = runner.forecast(ctx, arm, *runner.CALIBRATION)
    ratios = ctx.truth.loc[donors].to_numpy() / raw.clip(1)
    train_ids, targets, query, encoded, _, cat, light, _ = builder.fit_incoming(runner, ctx, arm)
    assert len(donors) == 123 and train_ids.intersection(targets).empty
    MODEL.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=MODEL.parent) as temp:
        out = Path(temp) / "candidate"
        out.mkdir()
        cat.save_model(str(out / "cat.cbm"))
        light.booster_.save_model(str(out / "light.txt"))
        np.save(out / "ratios.npy", ratios)
        (out / "schema.json").write_text(json.dumps(dict(columns=encoded.columns.tolist(), donors=list(donors))))
        loaded = Model(out)
        raw, _, _ = loaded.point(query)
        quantiles = bands(raw[:, None, :] * ratios)
        csv = frame(targets, quantiles).to_csv(index=False, lineterminator="\r\n").encode()
        if hashlib.sha256(csv).hexdigest() != REFERENCE:
            raise ValueError("Reloaded forecast differs from the Phase 6 historical release pin")
        manifest = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir()}
        (out / "manifest.json").write_text(json.dumps(manifest))
        out.rename(MODEL)
    print("Phase 6 forecast parity verified", REFERENCE)


if __name__ == "__main__":
    train()
