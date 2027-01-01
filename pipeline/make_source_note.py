"""Writes docs/data_source_note.md from the Agmarknet files. Run from the repo root."""
import csv
import hashlib
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

MARKETS = ["Kolar APMC", "Chintamani APMC"]      # add the other markets named in the BRD
START, END = date(2025, 12, 1), date(2026, 11, 30)
FOLDER = Path("data/market")


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


files = sorted(FOLDER.glob("*.csv"))
if len(files) != 12:
    sys.exit(f"Expected 12 files in {FOLDER}, found {len(files)}")
before = {f.name: checksum(f) for f in files}

found = {m: set() for m in MARKETS}
for f in files:
    market = None
    with f.open(newline="", encoding="utf-8-sig", errors="replace") as handle:
        for row in csv.reader(handle):
            text = " ".join(row)
            if "Market Name" in text:
                market = text.split(":", 1)[-1].strip(" ,")
                continue
            hit = re.search(r"\b\d{2}[/-]\d{2}[/-]\d{4}\b", text)
            if hit and market in found:
                day = datetime.strptime(hit.group().replace("-", "/"), "%d/%m/%Y").date()
                found[market].add(day)

for m in MARKETS:
    if not found[m]:
        sys.exit(f"No rows read for {m}. Send the first 10 lines of one CSV (public data).")

if any(checksum(f) != before[f.name] for f in files):
    sys.exit("A raw file changed during the run")

days = [START + timedelta(n) for n in range((END - START).days + 1)]
lines = [
    "# Data source note", "",
    "## Source",
    "https://agmarknet.gov.in (Date Wise Prices for Specified Commodity)", "",
    "## Download date", "1 January 2027", "",
    "## Markets and commodity",
    f"Commodity: Tomato. State: Karnataka. Markets used: {', '.join(MARKETS)}.",
    f"Period: {START} to {END}. Files: {len(files)}, one per month, in data/market/ (not committed).", "",
    "## Missing days",
    "Calendar days with no row in the downloaded files (may include holidays). Not filled.",
]
for m in MARKETS:
    missing = [d for d in days if d not in found[m]]
    lines += ["", f"### {m}: {len(found[m] & set(days))} days with data, {len(missing)} missing"]
    lines.append(", ".join(map(str, missing)) if missing else "None are missing.")
lines += ["", "## Checksums (SHA-256)",
          "Taken before and after the read and parse step. No hand edits.", "",
          "| File | Before | After |", "|---|---|---|"]
lines += [f"| {f.name} | {before[f.name]} | {checksum(f)} |" for f in files]

Path("docs").mkdir(exist_ok=True)
Path("docs/data_source_note.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
for m in MARKETS:
    print(m, "days with data:", len(found[m] & set(days)), "missing:", len(days) - len(found[m] & set(days)))
print("Wrote docs/data_source_note.md")
