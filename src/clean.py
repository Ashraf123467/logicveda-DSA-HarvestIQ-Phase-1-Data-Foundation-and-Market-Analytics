"""Standardize quantities to Quintals (Qtl) and ensure farmer IDs are coded with zero PII.
Run: python src/clean.py
"""
from pathlib import Path
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LOADED_PARQUET = ROOT / "data/loaded/raw_transactions.parquet"
OUT_DIR = ROOT / "data/clean"
SUMMARY_DIR = ROOT / "outputs"

# Unit conversion factors to Quintal (1 Qtl = 100 Kg; 1 Bori = 50 Kg = 0.5 Qtl)
UNIT_TO_QTL = {
    "QTL": 1.0,
    "QUINTAL": 1.0,
    "KG": 0.01,
    "BORI": 0.5,
}


def to_quintal(qty, unit):
    qty_val = pd.to_numeric(qty, errors="coerce")
    unit_key = str(unit).strip().upper()
    factor = UNIT_TO_QTL.get(unit_key)
    if pd.isna(qty_val) or factor is None:
        return None
    return round(float(qty_val) * factor, 4)


def main():
    if not LOADED_PARQUET.exists():
        raise FileNotFoundError(f"Missing {LOADED_PARQUET}. Run python src/load.py first.")

    con = duckdb.connect()
    df = con.execute(f"SELECT * FROM '{LOADED_PARQUET.as_posix()}'").df()

    # Safety check: ensure PII columns are absent
    for pii_col in ("PARTY_NAME", "MOBILE"):
        if pii_col in df.columns:
            df = df.drop(columns=[pii_col])

    # 1. Convert all quantities to one standard unit: Qtl (Quintal)
    df["QTY_QTL"] = [to_quintal(q, u) for q, u in zip(df["QTY"], df["UNIT"])]
    df["UNIT_STD"] = "Qtl"

    # 2. Ensure farmer identifiers are coded (e.g., F001, F002...) — fill blank PARTY_CODE safely
    party_clean = df["PARTY_CODE"].fillna("").astype(str).str.strip()
    unique_existing = sorted(c for c in party_clean.unique() if c != "")
    code_map = {c: c if c.startswith("F") else f"F{idx:03d}" for idx, c in enumerate(unique_existing, start=1)}

    df["FARMER_CODE"] = party_clean.map(code_map).fillna("UNKNOWN")

    # Select clean output columns (no raw PARTY_NAME / MOBILE)
    clean_cols = [
        "TXN_NO", "TXN_DATE", "TYPE", "FARMER_CODE", "VILLAGE", "VARIETY",
        "GRADE", "QTY_QTL", "UNIT_STD", "RATE", "AMOUNT", "MARKET",
        "PAY_DATE", "REMARKS", "OIL_PCT", "MOISTURE", "source_file", "source_row"
    ]
    clean_df = df[clean_cols]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clean_path = OUT_DIR / "clean_transactions.parquet"
    con.register("clean_t", clean_df)
    con.execute(f"COPY (SELECT * FROM clean_t ORDER BY source_file, source_row) TO '{clean_path.as_posix()}' (FORMAT parquet)")
    con.unregister("clean_t")

    # Save a non-PII summary CSV for GitHub verification
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    sample_summary = pd.DataFrame({
        "metric": ["total_clean_rows", "standard_unit", "unique_farmer_codes", "null_qty_qtl"],
        "value": [len(clean_df), "Qtl", clean_df["FARMER_CODE"].nunique(), int(clean_df["QTY_QTL"].isna().sum())],
    })
    sample_summary.to_csv(SUMMARY_DIR / "clean_summary.csv", index=False)

    print(f"Clean parquet saved: {clean_path} ({len(clean_df)} rows)")
    print(f"Unique units in UNIT_STD: {clean_df['UNIT_STD'].unique().tolist()}")
    print(f"Sample FARMER_CODE values: {clean_df['FARMER_CODE'].dropna().unique()[:5].tolist()}")


if __name__ == "__main__":
    main()
