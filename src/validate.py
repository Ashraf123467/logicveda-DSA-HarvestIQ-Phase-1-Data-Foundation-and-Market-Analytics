"""Validate loaded HarvestIQ parquet files and export duplicates/test rows.
Run: python src/validate.py
"""
import re
from pathlib import Path
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LOADED_DIR = ROOT / "data/loaded"
OUT_DIR = ROOT / "outputs"

EXPECTED_COLUMNS = [
    "TXN_NO",
    "TXN_DATE",
    "TYPE",
    "PARTY_CODE",
    "VILLAGE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "MARKET",
    "PAY_DATE",
    "REMARKS",
    "OIL_PCT",
    "MOISTURE",
]

DATE_START = pd.Timestamp("2025-12-01")
DATE_END = pd.Timestamp("2026-11-30")
VALID_TYPES = {"KHARID", "PURCHASE", "PUR", "TEL BIKRI", "KHAL BIKRI", "SALE"}
TEST_PATTERN = re.compile(r"\b(test|demo|sample|dummy)\b", re.IGNORECASE)


def parse_numeric(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.replace("%", "", regex=False).str.replace(",", "", regex=False).str.strip()
    return pd.to_numeric(cleaned, errors="coerce")


def main():
    raw_parquet = LOADED_DIR / "raw_transactions.parquet"
    aside_parquet = LOADED_DIR / "set_aside.parquet"

    if not raw_parquet.exists():
        raise FileNotFoundError(f"Missing {raw_parquet}. Run `python src/load.py` first.")

    con = duckdb.connect()
    df = con.execute(f"SELECT * FROM '{raw_parquet.as_posix()}'").df()
    aside_df = con.execute(f"SELECT * FROM '{aside_parquet.as_posix()}'").df() if aside_parquet.exists() else pd.DataFrame()

    missing_cols = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns: {missing_cols}")

    print(f"\n=== Column-Level Validation: raw_transactions.parquet ({len(df)} rows) ===")

    checks = {}

    # TXN_NO
    txn_ok = df["TXN_NO"].notna() & (df["TXN_NO"].astype(str).str.strip() != "")
    checks["TXN_NO"] = f"PASS={txn_ok.sum()}, FAIL={(~txn_ok).sum()} (rule: not empty)"

    # TXN_DATE
    parsed_date = pd.to_datetime(df["TXN_DATE"], dayfirst=True, errors="coerce")
    date_ok = parsed_date.notna() & (parsed_date >= DATE_START) & (parsed_date <= DATE_END)
    checks["TXN_DATE"] = f"PASS={date_ok.sum()}, FAIL={(~date_ok).sum()} (rule: valid date Dec 2025 - Nov 2026)"

    # TYPE
    norm_type = df["TYPE"].astype(str).str.strip().str.upper()
    type_ok = df["TYPE"].notna() & norm_type.isin(VALID_TYPES)
    checks["TYPE"] = f"PASS={type_ok.sum()}, FAIL={(~type_ok).sum()} (rule: recognized transaction type)"

    # PARTY_CODE (masked ID; no PII)
    pcode_ok = df["PARTY_CODE"].notna() & (df["PARTY_CODE"].astype(str).str.strip() != "")
    checks["PARTY_CODE"] = f"PASS={pcode_ok.sum()}, FAIL={(~pcode_ok).sum()} (rule: not empty; masked ID)"

    # VILLAGE
    vil_ok = df["VILLAGE"].notna() & (df["VILLAGE"].astype(str).str.strip() != "")
    checks["VILLAGE"] = f"PASS={vil_ok.sum()}, BLANK={(~vil_ok).sum()} (rule: not empty for R18)"

    # VARIETY
    var_ok = df["VARIETY"].notna() & (df["VARIETY"].astype(str).str.strip() != "")
    checks["VARIETY"] = f"PASS={var_ok.sum()}, FAIL={(~var_ok).sum()} (rule: not empty; Taramira segregated)"

    # GRADE
    grade_ok = df["GRADE"].notna() & (df["GRADE"].astype(str).str.strip() != "")
    checks["GRADE"] = f"PASS={grade_ok.sum()}, BLANK={(~grade_ok).sum()} (rule: not empty)"

    # QTY
    qty_num = parse_numeric(df["QTY"])
    qty_ok = qty_num.notna() & (qty_num > 0)
    checks["QTY"] = f"PASS={qty_ok.sum()}, FAIL={(~qty_ok).sum()} (rule: numeric > 0)"

    # UNIT
    norm_unit = df["UNIT"].astype(str).str.strip().str.upper()
    unit_ok = norm_unit.isin({"QTL", "BORI", "KG", "QUINTAL"})
    checks["UNIT"] = f"PASS={unit_ok.sum()}, FAIL={(~unit_ok).sum()} (rule: Qtl/Bori/Kg)"

    # RATE
    rate_num = parse_numeric(df["RATE"])
    rate_ok = rate_num.notna() & (rate_num > 0)
    checks["RATE"] = f"PASS={rate_ok.sum()}, FAIL={(~rate_ok).sum()} (rule: numeric > 0; <200 = per kg)"

    # AMOUNT
    amt_num = parse_numeric(df["AMOUNT"])
    amt_ok = amt_num.notna() & (amt_num > 0)
    checks["AMOUNT"] = f"PASS={amt_ok.sum()}, FAIL={(~amt_ok).sum()} (rule: numeric > 0)"

    # MARKET
    mkt_ok = df["MARKET"].notna() & (df["MARKET"].astype(str).str.strip() != "")
    checks["MARKET"] = f"PASS={mkt_ok.sum()}, BLANK={(~mkt_ok).sum()} (rule: market/gate source present)"

    # PAY_DATE
    pay_blank = df["PAY_DATE"].isna() | (df["PAY_DATE"].astype(str).str.strip() == "")
    pay_parsed = pd.to_datetime(df["PAY_DATE"], dayfirst=True, errors="coerce")
    pay_ok = pay_blank | pay_parsed.notna()
    checks["PAY_DATE"] = f"PASS={pay_ok.sum()}, BLANK={pay_blank.sum()}, FAIL={(~pay_ok).sum()} (rule: blank or valid date)"

    # REMARKS
    rem_blank = df["REMARKS"].isna() | (df["REMARKS"].astype(str).str.strip() == "")
    checks["REMARKS"] = f"POPULATED={(~rem_blank).sum()}, BLANK={rem_blank.sum()} (rule: free text, check for test/notes)"

    # OIL_PCT
    oil_raw = df["OIL_PCT"].astype(str).str.strip().str.lower()
    is_nt = oil_raw == "nt"
    is_blank_oil = df["OIL_PCT"].isna() | (oil_raw == "") | (oil_raw == "nan")
    oil_num = parse_numeric(df["OIL_PCT"])
    oil_ok = is_nt | (oil_num.notna() & (oil_num >= 25) & (oil_num <= 60))
    checks["OIL_PCT"] = (
        f"PASS={oil_ok.sum()}, NT_IMPUTED_42={is_nt.sum()}, "
        f"BLANK={is_blank_oil.sum()}, FAIL={(~oil_ok & ~is_blank_oil).sum()} "
        f"(rule: numeric 25-60 or 'nt'->42% flagged)"
    )

    # MOISTURE
    moist_num = parse_numeric(df["MOISTURE"])
    moist_blank = df["MOISTURE"].isna() | (df["MOISTURE"].astype(str).str.strip() == "")
    moist_ok = moist_blank | (moist_num.notna() & (moist_num >= 0) & (moist_num <= 30))
    checks["MOISTURE"] = (
        f"PASS={moist_ok.sum()}, BLANK={moist_blank.sum()}, "
        f"FAIL={(~moist_ok).sum()} (rule: numeric 0-30)"
    )

    for col, status in checks.items():
        print(f"  [{col}] {status}")

    # Collect Duplicates (from set_aside.parquet) + Test Rows (from raw_transactions.parquet)
    flagged_rows = []

    if not aside_df.empty:
        for _, r in aside_df.iterrows():
            flagged_rows.append({
                "source_file": r.get("source_file", ""),
                "source_row": r.get("source_row", ""),
                "TXN_NO": r.get("TXN_NO", ""),
                "TXN_DATE": r.get("TXN_DATE", ""),
                "TYPE": r.get("TYPE", ""),
                "VARIETY": r.get("VARIETY", ""),
                "reason": r.get("reason", "SET_ASIDE_DUPLICATE"),
            })

    test_mask = pd.Series(False, index=df.index)
    for col in ["TXN_NO", "TYPE", "PARTY_CODE", "VARIETY", "GRADE", "REMARKS"]:
        test_mask = test_mask | df[col].astype(str).str.contains(TEST_PATTERN, na=False)

    for _, r in df[test_mask].iterrows():
        flagged_rows.append({
            "source_file": r.get("source_file", ""),
            "source_row": r.get("source_row", ""),
            "TXN_NO": r.get("TXN_NO", ""),
            "TXN_DATE": r.get("TXN_DATE", ""),
            "TYPE": r.get("TYPE", ""),
            "VARIETY": r.get("VARIETY", ""),
            "reason": "TEST_ROW",
        })

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    flagged_path = OUT_DIR / "duplicates_and_test_rows.csv"
    pd.DataFrame(flagged_rows).to_csv(flagged_path, index=False)
    print(f"\n-> Duplicates & test rows saved to: {flagged_path} ({len(flagged_rows)} rows)")


if __name__ == "__main__":
    main()
