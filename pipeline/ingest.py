"""Week 2: load 12 monthly files into DuckDB as received, and reconcile row counts.

Put the files in data/raw/ and run:  make ingest
Needs: pip install duckdb pandas openpyxl
"""
import csv
import hashlib
import sys
from pathlib import Path

import duckdb
import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/clean")
EXPECTED_FILES = 12


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path):
    """Return every row (header first) as lists of text. Nothing is cleaned."""
    if path.suffix.lower() == ".xlsx":
        import openpyxl
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        if len(book.sheetnames) > 1:
            sys.exit(f"{path.name} has several sheets {book.sheetnames}; check which to load")
        return [["" if v is None else str(v) for v in row]
                for row in book.active.iter_rows(values_only=True)]
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            with path.open(newline="", encoding=encoding) as f:
                return list(csv.reader(f))
        except UnicodeDecodeError:
            continue
    sys.exit(f"Cannot decode {path.name}")


def column_names(header):
    names, seen = [], set()
    for i, col in enumerate(header, 1):
        base = col.strip() or f"column_{i}"
        name, n = base, 2
        while name.lower() in seen or name.startswith("_"):
            name, n = f"col{n}_{base.lstrip('_')}", n + 1
        seen.add(name.lower())
        names.append(name)
    return names


def main():
    files = sorted(p for p in RAW.glob("*") if p.suffix.lower() in (".csv", ".xlsx"))
    if len(files) < EXPECTED_FILES:
        sys.exit(f"Expected at least {EXPECTED_FILES} files in {RAW}, found {len(files)}")
    OUT.mkdir(parents=True, exist_ok=True)
    before = {p.name: checksum(p) for p in files}

    frames, set_aside, file_rows = [], [], {}
    for path in files:
        rows = read_rows(path)
        if not rows:
            sys.exit(f"{path.name} is empty")
        cols = column_names(rows[0])
        file_rows[path.name] = len(rows) - 1          # data rows, header excluded
        good, seen = [], set()
        party = cols.index("PARTY_NAME") if "PARTY_NAME" in cols else None
        for row_no, row in enumerate(rows[1:], 1):
            if not any(v.strip() for v in row):
                reason = "blank row"
            elif len(row) != len(cols):
                reason = f"expected {len(cols)} fields, got {len(row)}"
            elif party is not None and row[party].strip().lower() in ("test", "test entry"):
                reason = "test row"
            elif tuple(row) in seen:
                reason = "exact duplicate"
            else:
                seen.add(tuple(row))
                status, correction = "loaded", ""
                if party is not None and row[party] != row[party].strip():
                    row[party] = row[party].strip()
                    status = "loaded with correction"
                    correction = "removed extra spaces in PARTY_NAME"
                good.append([path.name, row_no, status, correction] + row)
                continue
            set_aside.append([path.name, row_no, reason, repr(row), "set aside"])
        frames.append(pd.DataFrame(good, columns=["_source_file", "_row_no", "_status", "_correction"] + cols, dtype=object))

    con = duckdb.connect(str(OUT / "harvestiq.duckdb"))
    aside = pd.DataFrame(set_aside, columns=["_source_file", "_row_no", "reason", "raw_row", "_status"], dtype=object)
    for table, df in (("raw_transactions", pd.concat(frames, ignore_index=True)), ("set_aside", aside)):
        select = ", ".join('CAST("{0}" AS VARCHAR) AS "{0}"'.format(c.replace('"', '""')) for c in df.columns)
        con.register("incoming", df)
        con.execute(f"DROP TABLE IF EXISTS {table}")
        con.execute(f"CREATE TABLE {table} AS SELECT {select} FROM incoming")
        con.unregister("incoming")

    def count(table, name):   # counted from the database, not from memory
        return con.execute(f"SELECT COUNT(*) FROM {table} WHERE _source_file = ?", [name]).fetchone()[0]

    log = []
    for path in files:
        loaded, aside_n = count("raw_transactions", path.name), count("set_aside", path.name)
        after = checksum(path)
        log.append({"file": path.name, "file_rows": file_rows[path.name], "loaded": loaded,
                    "set_aside": aside_n, "difference": file_rows[path.name] - loaded - aside_n,
                    "sha256_before": before[path.name], "sha256_after": after,
                    "unchanged": before[path.name] == after})

    counts = con.execute("""
        SELECT _status, COUNT(*) FROM (
            SELECT _status FROM raw_transactions
            UNION ALL SELECT _status FROM set_aside
        ) GROUP BY _status""").fetchall()
    print(counts, "total file rows:", sum(file_rows.values()))
    con.close()

    log = pd.DataFrame(log)
    log.to_csv(OUT / "load_log.csv", index=False)
    print(log.drop(columns=["sha256_before", "sha256_after"]).to_string(index=False))
    if (log["difference"] != 0).any() or not log["unchanged"].all():
        sys.exit("FAILED: check load_log.csv")
    print("PASSED: all files reconcile and are unchanged")


if __name__ == "__main__":
    main()