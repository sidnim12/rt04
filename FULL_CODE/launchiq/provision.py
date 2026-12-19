"""Provision pinned R4 inputs from an organizer ZIP, never overwrite a local file."""

import argparse
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def input_fingerprints():
    return {
        name: digest
        for digest, name in (line.split() for line in (ROOT / "research/outputs/inputs.sha256").read_text().splitlines())
    }


def verify_inputs():
    fingerprints = input_fingerprints()
    for name, digest in fingerprints.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Organizer fingerprint mismatch: {name}")
    return fingerprints


def provision(archive):
    files = {}
    with zipfile.ZipFile(archive) as z:
        for key, digest in input_fingerprints().items():
            path = ROOT / key
            if path.resolve() != path or not path.is_relative_to(ROOT):
                raise ValueError("Unexpected destination")
            info = z.getinfo("R4_New_Product_Demand_Forecasting/" + key)
            if info.file_size > 64 * 1024**2:
                raise ValueError("Unexpected size for " + key)
            content = z.read(info)
            if hashlib.sha256(content).hexdigest() != digest:
                raise ValueError("Organizer fingerprint mismatch for " + key)
            if path.exists():
                if path.read_bytes() != content:
                    raise ValueError("Different file already present at " + key)
            else:
                files[path] = content
    for path, content in files.items():
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as handle:
            handle.write(content)
    print(f"Organizer inputs verified. Added {len(files)} files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_path", type=Path)
    provision(parser.parse_args().zip_path)
