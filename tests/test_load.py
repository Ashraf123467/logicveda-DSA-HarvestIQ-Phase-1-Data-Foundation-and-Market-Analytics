import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from load import COLUMNS, split


def row(**kw):
    return {**{c: "x" for c in COLUMNS}, "TXN_NO": "T1", "QTY": "10", **kw}


def test_exact_duplicate_set_aside():
    loaded, aside = split(pd.DataFrame([row(), row()]))
    assert len(loaded) == 1 and aside.reason.tolist() == ["D11 exact duplicate"]


def test_quantity_one_copy_set_aside():
    loaded, aside = split(pd.DataFrame([row(), row(QTY="1")]))
    assert loaded.QTY.tolist() == ["10"] and aside.QTY.tolist() == ["1"]
