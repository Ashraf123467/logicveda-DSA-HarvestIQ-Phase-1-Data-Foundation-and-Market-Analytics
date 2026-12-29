"""Load the twelve monthly ledger files. Run: python src/load.py"""
import csv, hashlib, sys
from pathlib import Path
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT, LOGS = ROOT / "data/raw", ROOT / "data/loaded", ROOT / "logs"
COLUMNS = ["TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "PARTY_NAME", "MOBILE", "VILLAGE", "VARIETY",
           "GRADE", "QTY", "UNIT", "RATE", "AMOUNT", "MARKET", "PAY_DATE", "REMARKS", "OIL_PCT", "MOISTURE"]
PERSONAL = ["PARTY_NAME", "MOBILE"]  # never written outside data/raw (R11)


def fail(msg):
    sys.exit(f"LOAD STOPPED: {msg}")


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_file(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f) if r]
    header, data = rows[0], rows[1:]
    if sorted(header) != sorted(COLUMNS):
        fail(f"{path.name}: columns differ from the expected list")
    if any(len(r) != len(header) for r in data):
        fail(f"{path.name}: a row has the wrong number of fields")
    df = pd.DataFrame(data, columns=header)[COLUMNS]
    df["source_file"] = path.name
    df["source_row"] = range(2, len(df) + 2)  # line 1 is the header
    return df


def split(df):
    """Return (loaded, set_aside) under decisions D11 and D12."""
    df = df.copy()
    df["reason"] = ""
    df.loc[df.duplicated(COLUMNS), "reason"] = "D11 exact duplicate"
    live = df[df.reason == ""]
    for txn, group in live[live.TXN_NO.duplicated(keep=False)].groupby("TXN_NO"):
        ones = group[pd.to_numeric(group.QTY) == 1]
        if len(group) != 2 or len(ones) != 1:
            fail(f"{txn}: repeated TXN_NO not covered by D12")
        df.loc[ones.index, "reason"] = "D12 quantity-1 copy"
    return df[df.reason == ""].drop(columns="reason"), df[df.reason != ""]


def main():
    files = sorted(RAW.glob("*.csv"))
    if len(files) != 12:
        fail(f"expected 12 files in data/raw, found {len(files)}")
    before = {p.name: checksum(p) for p in files}
    frames = [read_file(p) for p in files]
    loaded, aside = split(pd.concat(frames, ignore_index=True))
    OUT.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(exist_ok=True)
    con = duckdb.connect()
    for name, table in [("raw_transactions", loaded), ("set_aside", aside)]:
        con.register("t", table.drop(columns=PERSONAL))
        con.execute(f"COPY (SELECT * FROM t ORDER BY source_file, source_row) "
                    f"TO '{(OUT / name).as_posix()}.parquet' (FORMAT parquet)")
        con.unregister("t")

    def counts(name):  # read back from disk, not from memory
        q = f"SELECT source_file, count(*) FROM '{(OUT / name).as_posix()}.parquet' GROUP BY 1"
        return dict(con.execute(q).fetchall())

    n_loaded, n_aside = counts("raw_transactions"), counts("set_aside")
    log = []
    for path, frame in zip(files, frames):
        n, a, b = len(frame), n_loaded.get(path.name, 0), n_aside.get(path.name, 0)
        after = checksum(path)
        log.append({"file": path.name, "file_rows": n, "loaded": a, "set_aside": b,
                    "difference": n - a - b, "sha256_before": before[path.name],
                    "sha256_after": after, "unchanged": after == before[path.name]})
    log = pd.DataFrame(log)
    log.to_csv(LOGS / "load_log.csv", index=False)
    print(log[["file", "file_rows", "loaded", "set_aside", "difference", "unchanged"]].to_string(index=False))
    print("TOTAL", log.file_rows.sum(), log.loaded.sum(), log.set_aside.sum(), log.difference.sum())
    print(aside.reason.value_counts().to_string())
    if log.difference.any() or not log.unchanged.all():
        fail("counts do not reconcile or a raw file changed")


if __name__ == "__main__":
    main()
