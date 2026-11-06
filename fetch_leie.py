#!/usr/bin/env python3
"""Download the OIG LEIE database and write a slim JSON file for the web page.

Usage:
    python fetch_leie.py                 # download from OIG
    python fetch_leie.py --source f.csv  # use a local CSV (for testing)

Only the Python standard library is used, so no installs are needed.
"""
import argparse
import csv
import hashlib
import io
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# Confirm this link against the "LEIE Database" section of
# https://oig.hhs.gov/exclusions/exclusions_list.asp if downloads ever fail.
LEIE_URL = "https://oig.hhs.gov/exclusions/downloadables/UPDATED.csv"

DATA_DIR = Path(__file__).parent / "data"
OUT_RECORDS = DATA_DIR / "leie.json"
OUT_META = DATA_DIR / "meta.json"

# Columns kept for the page (order matters: the page reads rows by position).
COLUMNS = ["LASTNAME", "FIRSTNAME", "MIDNAME", "BUSNAME", "NPI",
           "STATE", "SPECIALTY", "EXCLTYPE", "EXCLDATE"]


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "leie-checker/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", help="local CSV path instead of downloading")
    args = ap.parse_args()

    raw = Path(args.source).read_bytes() if args.source else download(LEIE_URL)
    digest = hashlib.sha256(raw).hexdigest()

    DATA_DIR.mkdir(exist_ok=True)
    if OUT_META.exists():
        old = json.loads(OUT_META.read_text())
        if old.get("sha256") == digest and not old.get("sample"):
            print("No change since last run; nothing to do.")
            return 0

    text = raw.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    reader.fieldnames = [f.strip().upper() for f in reader.fieldnames or []]
    missing = [c for c in COLUMNS if c not in reader.fieldnames]
    if missing:
        print(f"ERROR: expected columns missing from CSV: {missing}", file=sys.stderr)
        return 1

    rows = []
    for r in reader:
        row = [(r.get(c) or "").strip() for c in COLUMNS]
        if any(row[:4]):  # needs a person or business name
            rows.append(row)

    if len(rows) < 1000 and not args.source:
        print(f"ERROR: only {len(rows)} rows; refusing to overwrite good data.", file=sys.stderr)
        return 1

    OUT_RECORDS.write_text(json.dumps({"columns": COLUMNS, "rows": rows},
                                      separators=(",", ":")))
    OUT_META.write_text(json.dumps({
        "sha256": digest,
        "record_count": len(rows),
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": LEIE_URL if not args.source else args.source,
        "sample": False,
    }, indent=2))
    print(f"Wrote {len(rows)} records.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
