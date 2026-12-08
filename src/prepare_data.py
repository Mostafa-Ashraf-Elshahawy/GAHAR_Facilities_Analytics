"""Reproducible data preparation & feature engineering pipeline for GAHAR registry.

Reads ``data/raw/gahar_facilities_raw.csv`` (and snapshot timestamp from
``data/raw/gahar_facilities_raw.json`` if available), standardizes bilingual
taxonomies, flags registry integrity anomalies, engineers geographic/cycle
features, validates invariants, and writes ``data/processed/gahar_facilities_clean.csv``.

Run directly:
    python src/prepare_data.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = PROJECT_ROOT / "data" / "raw" / "gahar_facilities_raw.csv"
RAW_JSON = PROJECT_ROOT / "data" / "raw" / "gahar_facilities_raw.json"
PROCESSED_CSV = PROJECT_ROOT / "data" / "processed" / "gahar_facilities_clean.csv"

ZERO_VAR_COLS = [
    "isGreenFacility",
    "hasHealthInsuranceContract",
    "isPublished",
    "departmentCount",
    "serviceCount",
    "imageCount",
]

STATUS_EN_MAP = {
    "FullAccreditation": "Full Accreditation",
    "ConditionalAccreditation": "Conditional Accreditation",
    "رفض نهائي": "Final Refusal",
    "انتهاء اعتماد مبدئي": "Initial Accreditation Expired",
    "رفض - فرصة ثانية": "Refusal - Second Chance",
    "رفض": "Refused",
    "الغاء تسجيل": "Registration Cancelled",
    "انتهاء اعتماد": "Accreditation Expired",
    "إيقاف تسجيل/عزل": "Suspended / Isolated",
    "الغاء اعتماد مبدئي": "Initial Accreditation Cancelled",
}

TIER_MAP = {
    "Full Accreditation": "Full Accreditation",
    "Conditional Accreditation": "Conditional Accreditation",
    "Initial Accreditation Expired": "Expired / Cancelled",
    "Accreditation Expired": "Expired / Cancelled",
    "Registration Cancelled": "Expired / Cancelled",
    "Initial Accreditation Cancelled": "Expired / Cancelled",
    "Final Refusal": "Refused / Suspended",
    "Refusal - Second Chance": "Refused / Suspended",
    "Refused": "Refused / Suspended",
    "Suspended / Isolated": "Refused / Suspended",
}

ENTITY_EN_MAP = {
    "قطاع خاص": "Private Sector",
    "هيئة الرعاية الصحية": "Egypt Healthcare Authority (EHA)",
    "وزارة الصحة": "Ministry of Health (MOH)",
    "جامعية": "University Hospitals",
    "أمانة المراكز الطبية المتخصصة": "Specialized Medical Centers (SMC)",
    "القوات المسلحة": "Armed Forces (Military)",
    "جمعيات أهلية": "Civil Society / NGOs",
    "وزارة الداخلية قطاع الخدمات الطبية": "Ministry of Interior (Police)",
    "الهيئة العامة للتأمين الصحي": "Health Insurance Org. (HIO)",
    "الهيئة العامة للمستشفيات والمعاهد التعليمية": "Teaching Hospitals (GOTHI)",
    "هيئة قناة السويس": "Suez Canal Authority",
    "قطاع أعمال": "Public Business Enterprise",
    "الهيئة القومية لسكك حديد مصر": "Egyptian National Railways",
    "جهات سيادية": "Sovereign Entities",
}

SECTOR_LABEL_MAP = {
    "curative": "Public Curative (EHA / MOH / SMC)",
    "private": "Private & Enterprise",
    "university": "University & Teaching",
    "military": "Armed Forces (Military)",
    "social": "Civil Society (NGOs)",
    "police": "Ministry of Interior (Police)",
    "hio": "Health Insurance Org. (HIO)",
}

CATEGORY_LABEL_MAP = {
    "primary_care": "Primary Care Units",
    "hospital": "Hospitals",
    "pharmacy": "Pharmacies",
    "day_surgery": "Day Surgery / Medical Centers",
    "laboratory": "Laboratories",
    "private_clinic": "Private Clinics",
    "radiology": "Radiology Centers",
    "physical_therapy": "Physical Therapy Centers",
    "convalescence_long_term_care": "Convalescence / Long-Term Care",
}

GOVERNORATE_LABEL_MAP = {
    "ismailia": "Ismailia",
    "aswan": "Aswan",
    "cairo": "Cairo",
    "port_said": "Port Said",
    "luxor": "Luxor",
    "suez": "Suez",
    "alexandria": "Alexandria",
    "giza": "Giza",
    "minya": "Minya",
    "south_sinai": "South Sinai",
    "sharqia": "Sharqia",
    "gharbia": "Gharbia",
    "menoufia": "Menoufia",
    "beheira": "Beheira",
    "dakahlia": "Dakahlia",
    "kafr_el_sheikh": "Kafr El-Sheikh",
    "qalyubia": "Qalyubia",
    "sohag": "Sohag",
    "faiyum": "Faiyum",
    "asyut": "Asyut",
    "damietta": "Damietta",
    "beni_suef": "Beni Suef",
    "qena": "Qena",
    "matrouh": "Matrouh",
    "north_sinai": "North Sinai",
    "new_valley": "New Valley",
    "red_sea": "Red Sea",
    "unspecified": "Unspecified",
}

UHIS_PHASE1 = {"ismailia", "aswan", "port_said", "luxor", "suez", "south_sinai"}
GREATER_CAIRO = {"cairo", "giza", "qalyubia"}


def get_snapshot_date(raw_json_path: Path = RAW_JSON) -> pd.Timestamp:
    """Resolve snapshot date from raw JSON metadata or fallback to 2026-12-07."""
    if raw_json_path.exists():
        meta = json.loads(raw_json_path.read_text(encoding="utf-8"))
        fetched = meta.get("fetchedAtUtc")
        if fetched:
            return pd.to_datetime(fetched).tz_localize(None).normalize()
    return pd.Timestamp("2026-12-07")


def _classify_region(gov: str) -> str:
    if gov in UHIS_PHASE1:
        return "UHIS Phase 1 (6 Govs)"
    if gov in GREATER_CAIRO:
        return "Greater Cairo (3 Govs)"
    if gov == "unspecified":
        return "Unspecified"
    return "Other 18 Governorates"


def _bucket_validity(days: float) -> str:
    if pd.isna(days):
        return "Missing / Undated"
    if days <= 270:
        return "<= 9 Months (<=270d)"
    if days <= 460:
        return "~1 Year (271-460d)"
    if days <= 800:
        return "~2 Years (461-800d)"
    return "~3+ Years (>800d)"


def prepare_gahar_data(
    raw_csv: Path = RAW_CSV,
    output_csv: Path | None = PROCESSED_CSV,
) -> pd.DataFrame:
    """Clean, harmonize, and enrich the raw GAHAR registry dataset."""
    raw_df = pd.read_csv(raw_csv)
    df = raw_df.copy()

    # 1. Remove zero-variance unpopulated portal columns
    drop_cols = [c for c in ZERO_VAR_COLS if c in df.columns]
    df = df.drop(columns=drop_cols)

    # 2. Clean text whitespace & flag notes / duplicate names
    df["nameAr_clean"] = (
        df["nameAr"]
        .astype(str)
        .str.replace("\xa0", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
    df["has_notes"] = df["notes"].notna()
    df["is_duplicate_name"] = df.duplicated("nameAr_clean", keep=False)

    # 3. Standardize accreditation statuses & tiers
    df["accreditation_status_en"] = df["accreditationStatus"].map(STATUS_EN_MAP).fillna("Unspecified")
    df["accreditation_tier"] = df["accreditation_status_en"].map(TIER_MAP).fillna("Unspecified")
    df["is_accredited_any"] = df["accreditation_tier"].isin(
        ["Full Accreditation", "Conditional Accreditation"]
    )
    df["status_active_mismatch"] = df["isActive"] & df["accreditation_tier"].isin(
        ["Expired / Cancelled", "Unspecified"]
    )

    # 4. Harmonize categories, governorates, and administrative entities
    df["category_clean"] = df["category"].fillna("convalescence_long_term_care")
    df["category_label"] = df["category_clean"].map(CATEGORY_LABEL_MAP).fillna(df["category_clean"])
    df["governorate_clean"] = df["governorate"].fillna("unspecified")
    df["governorate_label"] = (
        df["governorate_clean"].map(GOVERNORATE_LABEL_MAP).fillna(df["governorate_clean"])
    )
    df["sector_macro"] = np.where(df["sector"] == "private", "Private / Enterprise", "Public / State")
    df["sector_label"] = df["sector"].map(SECTOR_LABEL_MAP).fillna(df["sector"])
    df["entity_en"] = df["sectorAr"].map(ENTITY_EN_MAP).fillna(df["sectorAr"])
    df["sector_misclassification_flag"] = (
        (df["sector"] == "private") & (df["sectorAr"] == "الهيئة القومية لسكك حديد مصر")
    )

    # 5. Parse dates, detect chronological anomalies, compute cycle durations & overdue status
    for col in ["registrationDate", "lastCycleDate", "reAccreditationDate"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    snap_date = get_snapshot_date()
    df["registration_year"] = df["registrationDate"].dt.year
    df["reaccreditation_year"] = df["reAccreditationDate"].dt.year
    df["reaccreditation_quarter"] = (
        df["reAccreditationDate"].dt.to_period("Q").astype(str).replace("NaT", np.nan)
    )
    df["date_order_anomaly"] = df["lastCycleDate"] < df["registrationDate"]
    df["accreditation_validity_days"] = (df["reAccreditationDate"] - df["lastCycleDate"]).dt.days
    df["validity_bucket"] = df["accreditation_validity_days"].apply(_bucket_validity)
    df["is_overdue_renewal"] = df["is_accredited_any"] & (df["reAccreditationDate"] < snap_date)
    df["yearOfIssue_clean"] = df["yearOfIssue"].astype("Int64")

    # 6. Geographic & UHIS policy flags
    df["is_uhis_phase1"] = df["governorate_clean"].isin(UHIS_PHASE1)
    df["region_group"] = df["governorate_clean"].map(_classify_region)

    # 7. Data integrity assertions
    assert len(df) == len(raw_df), "Row count changed unexpectedly during preparation!"
    assert df["id"].is_unique, "Primary key `id` must remain unique!"
    assert df["accreditation_tier"].isna().sum() == 0, "Unexpected nulls in accreditation_tier!"

    if output_csv is not None:
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        # Format dates as ISO strings for clean CSV output
        out = df.copy()
        for col in ["registrationDate", "lastCycleDate", "reAccreditationDate"]:
            out[col] = out[col].dt.strftime("%Y-%m-%d")
        out.to_csv(output_csv, index=False, encoding="utf-8-sig")

    return df


if __name__ == "__main__":
    cleaned = prepare_gahar_data()
    print(f"Prepared GAHAR dataset -> {PROCESSED_CSV} ({cleaned.shape[0]:,} rows x {cleaned.shape[1]} cols)")
    print(f"  status_active_mismatch     : {int(cleaned['status_active_mismatch'].sum())}")
    print(f"  date_order_anomaly         : {int(cleaned['date_order_anomaly'].sum())}")
    print(f"  is_overdue_renewal (active): {int(cleaned['is_overdue_renewal'].sum())}")
    print(f"  is_duplicate_name          : {int(cleaned['is_duplicate_name'].sum())}")
    print(f"  sector_misclassification   : {int(cleaned['sector_misclassification_flag'].sum())}")
