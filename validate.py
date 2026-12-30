import re
from pathlib import Path
import pandas as pd

# BRD Section 8 & Annexure B columns
EXPECTED_COLUMNS = [
    "TXN_NO",
    "TXN_DATE",
    "TYPE",
    "PARTY_NAME",
    "MOBILE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "OIL_PCT",
    "MOISTURE",
]

from src.validate import validate_dataframe
validate_dataframe(df, source_name="BOGM_Apr26.csv")

DATE_START = pd.Timestamp("2025-12-01")
DATE_END = pd.Timestamp("2026-11-30")
VALID_TYPES = {"KHARID", "PURCHASE", "PUR", "TEL BIKRI", "KHAL BIKRI", "SALE"}
TEST_PATTERN = re.compile(r"\b(test|demo|sample|dummy)\b", re.IGNORECASE)


def parse_numeric(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.replace("%", "", regex=False).str.strip()
    return pd.to_numeric(cleaned, errors="coerce")


def validate_dataframe(df: pd.DataFrame, source_name: str, output_dir: str = "outputs"):
    df = df.copy()
    df.columns = [c.strip().upper() for c in df.columns]

    # Check missing expected columns
    missing_cols = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"[{source_name}] Missing expected columns: {missing_cols}")

    print(f"\n=== Validation Results: {source_name} ({len(df)} rows) ===")

    # 1. Column-level checks (printed on every load)
    checks = {}

    # TXN_NO: not empty
    txn_ok = df["TXN_NO"].notna() & (df["TXN_NO"].astype(str).str.strip() != "")
    checks["TXN_NO"] = f"PASS={txn_ok.sum()}, FAIL={(~txn_ok).sum()} (rule: not empty)"

    # TXN_DATE: valid date within Dec 2025 - Nov 2026 (DD-MM-YYYY assumed for ambiguous)
    parsed_date = pd.to_datetime(df["TXN_DATE"], dayfirst=True, errors="coerce")
    date_ok = parsed_date.notna() & (parsed_date >= DATE_START) & (parsed_date <= DATE_END)
    checks["TXN_DATE"] = f"PASS={date_ok.sum()}, FAIL={(~date_ok).sum()} (rule: valid date Dec 2025 - Nov 2026)"

    # TYPE: non-empty & recognized value
    norm_type = df["TYPE"].astype(str).str.strip().str.upper()
    type_ok = df["TYPE"].notna() & norm_type.isin(VALID_TYPES)
    checks["TYPE"] = f"PASS={type_ok.sum()}, FAIL={(~type_ok).sum()} (rule: recognized transaction type)"

    # PARTY_NAME & MOBILE: presence check only (never print raw PII values!)
    party_ok = df["PARTY_NAME"].notna() & (df["PARTY_NAME"].astype(str).str.strip() != "")
    checks["PARTY_NAME"] = f"PASS={party_ok.sum()}, FAIL={(~party_ok).sum()} (rule: not empty; masked to farmer_code)"

    mobile_str = df["MOBILE"].astype(str).str.replace(r"\D", "", regex=True)
    mobile_ok = mobile_str.str.len() == 10
    checks["MOBILE"] = f"PASS={mobile_ok.sum()}, FAIL={(~mobile_ok).sum()} (rule: 10 digits; masked to farmer_code)"

    # VARIETY: not empty
    var_ok = df["VARIETY"].notna() & (df["VARIETY"].astype(str).str.strip() != "")
    checks["VARIETY"] = f"PASS={var_ok.sum()}, FAIL={(~var_ok).sum()} (rule: not empty; Taramira segregated)"

    # GRADE: not empty
    grade_ok = df["GRADE"].notna() & (df["GRADE"].astype(str).str.strip() != "")
    checks["GRADE"] = f"PASS={grade_ok.sum()}, FAIL={(~grade_ok).sum()} (rule: not empty)"

    # QTY: numeric > 0
    qty_num = parse_numeric(df["QTY"])
    qty_ok = qty_num.notna() & (qty_num > 0)
    checks["QTY"] = f"PASS={qty_ok.sum()}, FAIL={(~qty_ok).sum()} (rule: numeric > 0)"

    # UNIT: Qtl / Bori / Kg
    norm_unit = df["UNIT"].astype(str).str.strip().str.upper()
    unit_ok = norm_unit.isin({"QTL", "BORI", "KG", "QUINTAL"})
    checks["UNIT"] = f"PASS={unit_ok.sum()}, FAIL={(~unit_ok).sum()} (rule: Qtl/Bori/Kg)"

    # RATE: numeric > 0
    rate_num = parse_numeric(df["RATE"])
    rate_ok = rate_num.notna() & (rate_num > 0)
    checks["RATE"] = f"PASS={rate_ok.sum()}, FAIL={(~rate_ok).sum()} (rule: numeric > 0; <200 = per kg)"

    # OIL_PCT: "nt" -> 42.0% + flag; blank logged separately; numeric between 25 and 60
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

    # MOISTURE: blank allowed for review, numeric between 0 and 30
    moist_num = parse_numeric(df["MOISTURE"])
    moist_blank = df["MOISTURE"].isna() | (df["MOISTURE"].astype(str).str.strip() == "")
    moist_ok = moist_blank | (moist_num.notna() & (moist_num >= 0) & (moist_num <= 30))
    checks["MOISTURE"] = (
        f"PASS={moist_ok.sum()}, BLANK={moist_blank.sum()}, "
        f"FAIL={(~moist_ok).sum()} (rule: numeric 0-30)"
    )

    for col, status in checks.items():
        print(f"  [{col}] {status}")

    # 2. Identify Duplicate rows & Test rows (NO PII in output!)
    non_pii_cols = [c for c in EXPECTED_COLUMNS if c not in {"PARTY_NAME", "MOBILE"}]
    dup_mask = df.duplicated(keep="first")

    test_mask = pd.Series(False, index=df.index)
    for col in ["TXN_NO", "TYPE", "PARTY_NAME", "VARIETY", "GRADE"]:
        test_mask = test_mask | df[col].astype(str).str.contains(TEST_PATTERN, na=False)

    flagged = []
    for idx in df.index[dup_mask | test_mask]:
        reasons = []
        if dup_mask.loc[idx]:
            reasons.append("EXACT_DUPLICATE")
        if test_mask.loc[idx]:
            reasons.append("TEST_ROW")
        row_out = {
            "source_file": source_name,
            "row_number": int(idx) + 2,  # +2 assuming header row 1
            "TXN_NO": df.loc[idx, "TXN_NO"],
            "TXN_DATE": df.loc[idx, "TXN_DATE"],
            "TYPE": df.loc[idx, "TYPE"],
            "VARIETY": df.loc[idx, "VARIETY"],
            "reason": ";".join(reasons),
        }
        flagged.append(row_out)

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    flagged_path = Path(output_dir) / "duplicates_and_test_rows.csv"
    pd.DataFrame(flagged).to_csv(flagged_path, index=False)
    print(f"  -> Flagged duplicates/test rows saved to: {flagged_path} ({len(flagged)} rows)")

    return checks, flagged_path
