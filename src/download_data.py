"""Download and verify the Sample Superstore Retail Sales dataset."""

from __future__ import annotations

import hashlib
from pathlib import Path
import sys
import pandas as pd
import requests

DATA_URLS = [
    "https://raw.githubusercontent.com/leonism/sample-superstore/master/data/superstore.csv",
]

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_FILE = RAW_DIR / "superstore_sales.csv"


def sha256_file(path: Path) -> str:
    """Compute SHA-256 checksum for a local file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_dataset(force: bool = False) -> Path:
    """Download the raw Superstore Sales CSV if missing or forced."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if RAW_FILE.exists() and not force:
        df = pd.read_csv(RAW_FILE, encoding="latin1")
        print(f"Dataset already present: {RAW_FILE} ({df.shape[0]:,} rows x {df.shape[1]} cols)")
        return RAW_FILE

    last_error: Exception | None = None
    for url in DATA_URLS:
        try:
            print(f"Downloading dataset from {url} ...")
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            RAW_FILE.write_bytes(resp.content)
            df = pd.read_csv(RAW_FILE, encoding="latin1")
            checksum = sha256_file(RAW_FILE)
            print(
                f"Saved {RAW_FILE} | {df.shape[0]:,} rows x {df.shape[1]} cols | "
                f"{RAW_FILE.stat().st_size:,} bytes | SHA-256: {checksum[:16]}..."
            )
            return RAW_FILE
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            print(f"Mirror failed ({url}): {exc}", file=sys.stderr)

    raise RuntimeError(f"All dataset download mirrors failed: {last_error}")


if __name__ == "__main__":
    force_flag = "--force" in sys.argv
    download_dataset(force=force_flag)

