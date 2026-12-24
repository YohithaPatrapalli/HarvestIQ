import subprocess
import sys
from pathlib import Path

import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "pipeline" / "ingest.py"


def test_rows_reconcile_and_rerun_adds_nothing(tmp_path):
    raw = tmp_path / "data" / "raw"
    raw.mkdir(parents=True)
    for i in range(1, 13):   # made-up rows: 1 good, 1 blank, 1 broken
        (raw / f"m{i:02}.csv").write_text("Date,Crop,Qty\n01-01-2025,Basmati,10\n\nbad,row\n")
    for _ in range(2):
        subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
        log = pd.read_csv(tmp_path / "data" / "clean" / "load_log.csv")
        assert (log.file_rows == 3).all()
        assert (log.loaded == 1).all()
        assert (log.set_aside == 2).all()
        assert log.unchanged.all()


def test_duplicates_and_test_rows_are_set_aside(tmp_path):
    raw = tmp_path / "data" / "raw"
    raw.mkdir(parents=True)
    for i in range(1, 13):
        (raw / f"m{i:02}.csv").write_text("PARTY_NAME,QTY\nA,10\nA,10\nTEST,1\n")
    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
    log = pd.read_csv(tmp_path / "data" / "clean" / "load_log.csv")
    assert (log.loaded == 1).all()
    assert (log.set_aside == 2).all()
