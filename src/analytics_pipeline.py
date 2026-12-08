"""Unified statistical analytics & clean visualization pipeline for GAHAR.

Generates:
  - Diagnostic audit charts (01–03) for Requirement 2 (Data Understanding & Quality)
  - Simplified, executive EDA & Visualization suite (04–07) for Requirement 5 (Member 4: Kareem Alaa)
  - Complete verified statistical summary JSON for notebooks, reports, and dashboard.

Run directly:
    python src/analytics_pipeline.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, kruskal, mannwhitneyu

from prepare_data import PROCESSED_CSV, PROJECT_ROOT, RAW_CSV, prepare_gahar_data

VIZ_DIR = PROJECT_ROOT / "visualizations"
REPORTS_DIR = PROJECT_ROOT / "reports"

# ---------------------------------------------------------------------------
# Unified Healthcare Executive Color Palette (Colorblind-Conscious & Semantic)
# ---------------------------------------------------------------------------
PALETTE = {
    "navy": "#0F2942",
    "slate_blue": "#2B5B84",
    "uhis_teal": "#0D9488",
    "cairo_blue": "#1D4ED8",
    "other_slate": "#64748B",
    "full": "#0F766E",         # Full Accreditation (Emerald Teal)
    "conditional": "#D97706",  # Conditional Accreditation (Warm Amber)
    "expired": "#6366F1",      # Expired / Cancelled (Indigo)
    "refused": "#DC2626",      # Refused / Suspended (Crimson)
    "unspecified": "#94A3B8",  # Unspecified (Neutral Gray)
    "bg_tint": "#F8FAFC",
    "grid": "#E2E8F0",
    "text": "#0F172A",
    "muted": "#475569",
}

TIER_ORDER = [
    "Full Accreditation",
    "Conditional Accreditation",
    "Expired / Cancelled",
    "Refused / Suspended",
    "Unspecified",
]

TIER_COLORS = {
    "Full Accreditation": PALETTE["full"],
    "Conditional Accreditation": PALETTE["conditional"],
    "Expired / Cancelled": PALETTE["expired"],
    "Refused / Suspended": PALETTE["refused"],
    "Unspecified": PALETTE["unspecified"],
}

REGION_ORDER = [
    "UHIS Phase 1 (6 Govs)",
    "Greater Cairo (3 Govs)",
    "Other 18 Governorates",
]

REGION_COLORS = {
    "UHIS Phase 1 (6 Govs)": PALETTE["uhis_teal"],
    "Greater Cairo (3 Govs)": PALETTE["cairo_blue"],
    "Other 18 Governorates": PALETTE["other_slate"],
    "Unspecified": PALETTE["unspecified"],
}


def _configure_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "axes.grid": True,
        "grid.color": PALETTE["grid"],
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
        "grid.alpha": 0.85,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12.2,
        "axes.titleweight": "bold",
        "axes.titlecolor": PALETTE["navy"],
        "axes.labelsize": 10.2,
        "axes.labelcolor": PALETTE["text"],
        "xtick.color": PALETTE["muted"],
        "ytick.color": PALETTE["muted"],
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#E2E8F0",
        "legend.framealpha": 0.96,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


def _add_footer(fig: plt.Figure, note: str = "") -> None:
    base = "Source: GAHAR Public Facilities Registry API (Egypt)  |  n = 1,144 facilities  |  Snapshot: Dec 2026"
    text = f"{base}  |  {note}" if note else base
    fig.text(0.01, -0.02, text, fontsize=8.2, color=PALETTE["muted"], style="italic")


def _save(fig: plt.Figure, filename: str) -> Path:
    VIZ_DIR.mkdir(parents=True, exist_ok=True)
    path = VIZ_DIR / filename
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white", pad_inches=0.22)
    plt.close(fig)
    return path


def run_statistical_tests(df: pd.DataFrame) -> dict[str, Any]:
    """Run Chi-square independence tests, Cramér's V, Mann-Whitney U, and Kruskal-Wallis."""
    sub = df[df["accreditation_tier"] != "Unspecified"].copy()
    chi2_rows = []
    for col, label in [
        ("is_uhis_phase1", "UHIS Phase 1 Status"),
        ("region_group", "Regional Group (UHIS / Cairo / Other)"),
        ("sector_macro", "Macro Sector (Public vs. Private)"),
        ("sector_label", "Raw Sector Taxonomy"),
        ("category_label", "Facility Category"),
        ("yearOfIssue_clean", "Standards Edition Year"),
    ]:
        s2 = sub.dropna(subset=[col])
        ct = pd.crosstab(s2[col], s2["accreditation_tier"])
        chi2, p, dof, exp = chi2_contingency(ct)
        n = int(ct.to_numpy().sum())
        min_dim = min(ct.shape) - 1
        cramers_v = float(np.sqrt(chi2 / (n * min_dim))) if min_dim > 0 else float("nan")
        chi2_rows.append({
            "factor": col,
            "label": label,
            "n": n,
            "chi2": round(float(chi2), 2),
            "dof": int(dof),
            "p_value": float(p),
            "cramers_v": round(cramers_v, 3),
            "sparse_cells_lt5": int((exp < 5).sum()),
            "total_cells": int(exp.size),
        })

    vd = df.dropna(subset=["accreditation_validity_days"])
    full_d = vd.loc[vd["accreditation_tier"] == "Full Accreditation", "accreditation_validity_days"]
    cond_d = vd.loc[vd["accreditation_tier"] == "Conditional Accreditation", "accreditation_validity_days"]
    mw_u, mw_p = mannwhitneyu(full_d, cond_d, alternative="two-sided")

    tier_groups = [
        g["accreditation_validity_days"].values
        for _, g in vd.groupby("accreditation_tier")
        if len(g) >= 5
    ]
    kw_h, kw_p = kruskal(*tier_groups)

    gov_counts = df[df["governorate_clean"] != "unspecified"]["governorate_clean"].value_counts()
    shares = gov_counts / gov_counts.sum()
    hhi = float((shares ** 2).sum() * 10000)

    return {
        "chi2_tests": chi2_rows,
        "validity_tests": {
            "mann_whitney_u": round(float(mw_u), 1),
            "mann_whitney_p": float(mw_p),
            "full_median_days": float(full_d.median()),
            "full_mean_days": round(float(full_d.mean()), 1),
            "cond_median_days": float(cond_d.median()),
            "cond_mean_days": round(float(cond_d.mean()), 1),
            "kruskal_h": round(float(kw_h), 2),
            "kruskal_p": float(kw_p),
        },
        "concentration": {
            "uhis_phase1_count": int(df["is_uhis_phase1"].sum()),
            "uhis_phase1_pct": round(float(df["is_uhis_phase1"].mean() * 100), 2),
            "top5_govs_count": int(gov_counts.head(5).sum()),
            "top5_govs_pct": round(float(gov_counts.head(5).sum() / len(df) * 100), 2),
            "top10_govs_count": int(gov_counts.head(10).sum()),
            "top10_govs_pct": round(float(gov_counts.head(10).sum() / len(df) * 100), 2),
            "bottom10_govs_count": int(gov_counts.tail(10).sum()),
            "bottom10_govs_pct": round(float(gov_counts.tail(10).sum() / len(df) * 100), 2),
            "governorate_hhi": round(hhi, 1),
        },
    }


def generate_all_visualizations(raw_df: pd.DataFrame, df: pd.DataFrame, stats_res: dict[str, Any]) -> list[Path]:
    """Generate diagnostic charts (01–03) and streamlined executive EDA showcase (04–07)."""
    _configure_style()
    saved: list[Path] = []

    # Remove stale or superseded chart filenames so visualizations/ stays clean (01–07)
    for stale in [
        "04_accreditation_tier_by_sector.png",
        "04_accreditation_funnel_and_entity_paradox.png",
        "05_top_governorates_uhis_highlight.png",
        "05_governorate_coverage_and_uhis_equity.png",
        "06_reaccreditation_pipeline_2025_2029.png",
        "06_facility_category_outcomes_matrix.png",
        "07_registration_growth_and_uhis_expansion.png",
        "08_reaccreditation_pipeline_2026_2029.png",
        "09_validity_cycles_and_standards_editions.png",
        "10_gov_category_heatmap_and_risk_map.png",
    ]:
        p = VIZ_DIR / stale
        if p.exists():
            p.unlink()

    # =======================================================================
    # CHART 01 (Req 2): Missing Values & Unpopulated Portal Fields Audit
    # =======================================================================
    fig, ax = plt.subplots(figsize=(10.8, 5.4))
    null_cnt = raw_df.isna().sum()
    miss = null_cnt[null_cnt > 0].sort_values(ascending=True)
    miss_pct = miss / len(raw_df) * 100.0
    bar_cols = [PALETTE["refused"] if c == "accreditationStatus" else PALETTE["navy"] for c in miss.index]
    bars = ax.barh(miss.index, miss_pct.values, color=bar_cols, height=0.62, alpha=0.92)
    for bar, cnt, pct in zip(bars, miss.values, miss_pct.values):
        ax.text(pct + 1.0, bar.get_y() + bar.get_height() / 2, f"{cnt:,} ({pct:.1f}%)",
                va="center", fontsize=9.3, fontweight="bold", color=PALETTE["text"])
    ax.set_xlim(0, 86)
    ax.set_xlabel("Missing Values (% of 1,144 Facilities)")
    ax.set_title("Raw GAHAR Registry Missingness Diagnostic (9 of 24 Fields Contain Nulls)", loc="left", pad=12)
    ax.text(
        0.52, 0.24,
        "Additional Schema Audit Finding:\n"
        "• 6 portal fields have ZERO variance (100% constant):\n"
        "  isGreenFacility=False, hasHealthInsuranceContract=False,\n"
        "  isPublished=True, departmentCount=0, serviceCount=0, imageCount=0\n"
        "• 18 facilities lack accreditationStatus (highlighted in red)\n"
        "• 24–25 facilities lack registration/re-accreditation dates",
        transform=ax.transAxes,
        fontsize=8.6,
        color=PALETTE["text"],
        bbox=dict(boxstyle="round,pad=0.55", facecolor=PALETTE["bg_tint"], edgecolor="#CBD5E1"),
    )
    _add_footer(fig, "Req 2 Data Quality Audit")
    saved.append(_save(fig, "01_missing_values_diagnostic.png"))

    # =======================================================================
    # CHART 02 (Req 2): Accreditation Status vs. isActive Consistency
    # =======================================================================
    fig, ax = plt.subplots(figsize=(11.2, 5.8))
    ct_en = pd.crosstab(
        df["accreditation_status_en"],
        df["isActive"].map({True: "isActive = True", False: "isActive = False"}),
    )
    ct_en["Total"] = ct_en.sum(axis=1)
    ct_en = ct_en.sort_values("Total", ascending=True)
    y_pos = np.arange(len(ct_en))
    false_vals = ct_en.get("isActive = False", pd.Series(0, index=ct_en.index)).values
    true_vals = ct_en.get("isActive = True", pd.Series(0, index=ct_en.index)).values

    mismatch_statuses = {
        "Initial Accreditation Expired", "Unspecified",
        "Registration Cancelled", "Accreditation Expired", "Initial Accreditation Cancelled",
    }
    true_colors = [
        PALETTE["conditional"] if st in mismatch_statuses else PALETTE["full"]
        for st in ct_en.index
    ]

    ax.barh(y_pos, false_vals, color=PALETTE["refused"], height=0.64, label="isActive = False (Properly Deactivated)")
    ax.barh(y_pos, true_vals, left=false_vals, color=true_colors, height=0.64)

    for i, (st, tot) in enumerate(zip(ct_en.index, ct_en["Total"].values)):
        tag = "  ⚠ Mismatch" if st in mismatch_statuses else ""
        col_txt = PALETTE["conditional"] if st in mismatch_statuses else PALETTE["text"]
        ax.text(tot + 7, i, f"{tot:,}{tag}", va="center", fontsize=8.8, fontweight="bold", color=col_txt)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(ct_en.index, fontsize=9.3)
    ax.set_xlim(0, 740)
    ax.set_xlabel("Number of Facilities")
    ax.set_title("Registry Governance Audit: 61 Expired, Cancelled, or Unspecified Facilities Still Flagged Active", loc="left", pad=12)
    handles = [
        mpatches.Patch(color=PALETTE["full"], label="isActive = True (Accredited — Consistent)"),
        mpatches.Patch(color=PALETTE["conditional"], label="isActive = True (Expired / Cancelled / Unspecified — 61 Mismatches)"),
        mpatches.Patch(color=PALETTE["refused"], label="isActive = False (Refused / Suspended — Consistent)"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8.5)
    ax.text(
        0.48, 0.34,
        "Data Governance Spotlight:\n"
        "• 43 Expired/Cancelled + 18 Unspecified = 61 mismatches (5.3%)\n"
        "• 47 of 61 mismatches (77.0%) occur in the Private Sector\n"
        "• Plus 38 date-order inversions (lastCycleDate < registrationDate)",
        transform=ax.transAxes,
        fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#FFFBEB", edgecolor="#FDE68A"),
    )
    _add_footer(fig, "Req 2 Cross-Field Consistency Audit")
    saved.append(_save(fig, "02_status_vs_active_consistency.png"))

    # =======================================================================
    # CHART 03 (Req 2): Initial Governorate & Sector Coverage Overview
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 5.7), gridspec_kw={"width_ratios": [1.1, 1.05]})
    fig.subplots_adjust(wspace=0.56)

    top12 = df.groupby(["governorate_label", "is_uhis_phase1"]).size().reset_index(name="count")
    top12 = top12.sort_values("count", ascending=False).head(12).sort_values("count", ascending=True)
    g_cols = [PALETTE["uhis_teal"] if u else PALETTE["navy"] for u in top12["is_uhis_phase1"]]
    ax1.barh(top12["governorate_label"], top12["count"], color=g_cols, height=0.65)
    for i, c in enumerate(top12["count"]):
        ax1.text(c + 2.5, i, f"{c} ({c/len(df)*100:.1f}%)", va="center", fontsize=8.4, fontweight="bold", color=PALETTE["text"])
    ax1.set_xlim(0, 195)
    ax1.set_xlabel("Registered Facilities")
    ax1.set_title("A. Top 12 Governorates (Teal = UHIS Phase 1)", loc="left", fontsize=11.2)

    sec_c = df["sector_label"].value_counts().sort_values(ascending=True)
    sec_lbls = [s.replace(" (", "\n(") for s in sec_c.index]
    ax2.barh(sec_lbls, sec_c.values, color=PALETTE["slate_blue"], height=0.62)
    for i, c in enumerate(sec_c.values):
        ax2.text(c + 10, i, f"{c} ({c/len(df)*100:.1f}%)", va="center", fontsize=8.5, fontweight="bold", color=PALETTE["text"])
    ax2.set_xlim(0, 790)
    ax2.set_xlabel("Registered Facilities")
    ax2.set_title("B. Facility Volume by Raw Sector Taxonomy", loc="left", fontsize=11.2)

    fig.suptitle(
        "Registry Coverage Overview: All 6 UHIS Phase 1 Governorates Rank in the Top 10 Nationwide",
        fontsize=13.5, fontweight="bold", color=PALETTE["navy"], y=1.01,
    )
    _add_footer(fig, "Req 2 Coverage Profile")
    saved.append(_save(fig, "03_governorate_and_sector_coverage.png"))

    # Helper: Simplified 4-bucket outcome column for ultra-clean executive visuals
    simple_map = {
        "Full Accreditation": "Full Accreditation",
        "Conditional Accreditation": "Conditional Accreditation",
        "Refused / Suspended": "Adverse (Refused / Expired)",
        "Expired / Cancelled": "Adverse (Refused / Expired)",
        "Unspecified": "Unspecified",
    }
    SIMPLE_ORDER = [
        "Full Accreditation",
        "Conditional Accreditation",
        "Adverse (Refused / Expired)",
        "Unspecified",
    ]
    SIMPLE_COLORS = {
        "Full Accreditation": PALETTE["full"],
        "Conditional Accreditation": PALETTE["conditional"],
        "Adverse (Refused / Expired)": PALETTE["refused"],
        "Unspecified": PALETTE["unspecified"],
    }
    simple_tier = df["accreditation_tier"].map(simple_map).fillna("Unspecified")

    # =======================================================================
    # CHART 04 (Req 5 — Kareem #1): National Overview & Top 6 Entities Paradox
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 6.0), gridspec_kw={"width_ratios": [0.95, 1.35]})
    fig.subplots_adjust(wspace=0.48, top=0.82)

    # Panel A: Clean Donut Chart of National Outcomes
    sc = simple_tier.value_counts().reindex(SIMPLE_ORDER).fillna(0).astype(int)
    wedges, _ = ax1.pie(
        sc.values,
        colors=[SIMPLE_COLORS[k] for k in SIMPLE_ORDER],
        startangle=90,
        counterclock=False,
        wedgeprops=dict(width=0.38, edgecolor="white", linewidth=2.5),
    )
    ax1.text(0, 0.10, "87.8%", ha="center", va="center", fontsize=24, fontweight="bold", color=PALETTE["navy"])
    ax1.text(0, -0.14, "Accredited\n(1,004 of 1,144)", ha="center", va="center", fontsize=9.6, fontweight="bold", color=PALETTE["muted"])
    ax1.set_title("A. National Accreditation Mix", loc="center", fontsize=11.8, pad=8)

    donut_labels = [
        f"Full Accreditation: {sc['Full Accreditation']:,} ({sc['Full Accreditation']/len(df)*100:.1f}%)",
        f"Conditional: {sc['Conditional Accreditation']:,} ({sc['Conditional Accreditation']/len(df)*100:.1f}%)",
        f"Adverse (Refused/Expired): {sc['Adverse (Refused / Expired)']:,} ({sc['Adverse (Refused / Expired)']/len(df)*100:.1f}%)",
        f"Unspecified: {sc['Unspecified']:,} ({sc['Unspecified']/len(df)*100:.1f}%)",
    ]
    ax1.legend(wedges, donut_labels, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=1, fontsize=8.6, frameon=True)

    # Panel B: Top 6 Entities (Covers 95.8% of Egypt's Registry) — Exposes EHA vs. MOH Gap
    short_ent = {
        "Egypt Healthcare Authority (EHA)": "Healthcare Authority (EHA)",
        "Private Sector": "Private Sector",
        "Ministry of Health (MOH)": "Ministry of Health (MOH)",
        "University Hospitals": "University Hospitals",
        "Specialized Medical Centers (SMC)": "Specialized Med. Centers",
        "Armed Forces (Military)": "Armed Forces (Military)",
    }
    top6_entities = df["entity_en"].value_counts().head(6).index.tolist()
    sub_ent = df[df["entity_en"].isin(top6_entities)]
    ct_ent = pd.crosstab(sub_ent["entity_en"], simple_tier.loc[sub_ent.index], normalize="index") * 100.0
    ct_ent = ct_ent.reindex(columns=SIMPLE_ORDER, fill_value=0.0)
    ent_n = sub_ent["entity_en"].value_counts()
    ct_ent["__n__"] = ent_n.loc[ct_ent.index]
    ct_ent = ct_ent.sort_values("Full Accreditation", ascending=True)

    ye = np.arange(len(ct_ent))
    left_acc = np.zeros(len(ct_ent))
    for t in SIMPLE_ORDER:
        vals = ct_ent[t].values
        ax2.barh(ye, vals, left=left_acc, color=SIMPLE_COLORS[t], height=0.58)
        for i, v in enumerate(vals):
            if v >= 9.0:
                ax2.text(left_acc[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                         color="white", fontweight="bold", fontsize=9.2)
        left_acc += vals

    ax2.set_yticks(ye)
    ax2.set_yticklabels([f"{short_ent.get(e, e)}\n(n = {int(n)})" for e, n in zip(ct_ent.index, ct_ent["__n__"])], fontsize=9.4)
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Share of Entity Facilities (%)")
    ax2.set_title("B. Top 6 Entities: EHA (85% Full) vs. MOH (91% Conditional)", loc="left", fontsize=11.8, pad=10)

    simple_handles = [mpatches.Patch(color=SIMPLE_COLORS[t], label=t) for t in SIMPLE_ORDER]
    fig.legend(handles=simple_handles, loc="upper center", bbox_to_anchor=(0.64, 0.92), ncol=4, fontsize=8.8, frameon=True)
    fig.suptitle(
        "Who Achieves Full Accreditation? National Mix & The EHA vs. MOH Quality Gap",
        fontsize=14.0, fontweight="bold", color=PALETTE["navy"], y=0.98,
    )
    fig.text(
        0.01, -0.09,
        "Source: GAHAR Public Facilities Registry API (Egypt)  |  n = 1,144 facilities  |  Snapshot: Dec 2026  |  Req 5 EDA (#1 of 4) — Top 6 entities represent 1,096 of 1,144 facilities (95.8%)",
        fontsize=8.2, color=PALETTE["muted"], style="italic",
    )
    saved.append(_save(fig, "04_accreditation_and_entity_paradox.png"))

    # =======================================================================
    # CHART 05 (Req 5 — Kareem #2): Geography & UHIS Phase 1 Readiness
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 5.8), gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.subplots_adjust(wspace=0.42, top=0.82)

    # Panel A: Top 10 Governorates (Teal = UHIS Phase 1, Navy = Other)
    gov_agg = (
        df[df["governorate_clean"] != "unspecified"]
        .groupby(["governorate_label", "is_uhis_phase1"])
        .agg(
            total=("id", "count"),
            full_pct=("accreditation_tier", lambda s: (s == "Full Accreditation").mean() * 100.0),
        )
        .reset_index()
        .sort_values("total", ascending=False)
        .head(10)
        .sort_values("total", ascending=True)
    )
    g_cols = [PALETTE["uhis_teal"] if u else PALETTE["navy"] for u in gov_agg["is_uhis_phase1"]]
    ax1.barh(gov_agg["governorate_label"], gov_agg["total"], color=g_cols, height=0.64)
    for i, r in enumerate(gov_agg.itertuples()):
        ax1.text(r.total + 2.5, i, f"{r.total}  ({r.full_pct:.0f}% Full)",
                 va="center", fontsize=8.8, fontweight="bold", color=PALETTE["text"])
    ax1.set_xlim(0, 205)
    ax1.set_xlabel("Registered Facilities")
    ax1.set_title("A. Top 10 Governorates (All 6 UHIS Phase 1 Rank in Top 10)", loc="left", fontsize=11.4, pad=10)
    ax1.legend(
        handles=[
            mpatches.Patch(color=PALETTE["uhis_teal"], label="UHIS Phase 1 (6 Govs = 48.4% of Egypt)"),
            mpatches.Patch(color=PALETTE["navy"], label="Other Governorates"),
        ],
        loc="lower right",
        fontsize=8.6,
    )

    # Panel B: Clean 3-Bar Regional Comparison
    reg_sub = df[df["region_group"].isin(REGION_ORDER)]
    reg_ct = pd.crosstab(reg_sub["region_group"], simple_tier.loc[reg_sub.index], normalize="index") * 100.0
    reg_ct = reg_ct.reindex(index=REGION_ORDER[::-1], columns=SIMPLE_ORDER, fill_value=0.0)
    reg_n = reg_sub["region_group"].value_counts()

    yr = np.arange(len(reg_ct))
    l_acc = np.zeros(len(reg_ct))
    for t in SIMPLE_ORDER:
        vals = reg_ct[t].values
        ax2.barh(yr, vals, left=l_acc, color=SIMPLE_COLORS[t], height=0.52)
        for i, v in enumerate(vals):
            if v >= 8.0:
                ax2.text(l_acc[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                         color="white", fontweight="bold", fontsize=9.8)
        l_acc += vals

    ax2.set_yticks(yr)
    ax2.set_yticklabels([f"{r}\n(n = {reg_n[r]})" for r in reg_ct.index], fontsize=9.4)
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Share of Facilities (%)")
    ax2.set_title("B. Accreditation Quality Gap Across Egypt's Regions", loc="left", fontsize=11.4, pad=10)
    ax2.legend(handles=simple_handles, loc="upper center", bbox_to_anchor=(0.48, -0.18), ncol=2, fontsize=8.4)

    fig.suptitle(
        "Where Are Accredited Facilities? 6 UHIS Governorates Lead in Both Volume (48.4%) & Full Accreditation (79.6%)",
        fontsize=13.6, fontweight="bold", color=PALETTE["navy"], y=0.97,
    )
    fig.text(
        0.01, -0.06,
        "Source: GAHAR Public Facilities Registry API (Egypt)  |  n = 1,144 facilities  |  Req 5 EDA (#2 of 4) — Bottom 10 govs = 11.3% (Red Sea 3, New Valley 4)",
        fontsize=8.2, color=PALETTE["muted"], style="italic",
    )
    saved.append(_save(fig, "05_geography_and_uhis_readiness.png"))

    # =======================================================================
    # CHART 06 (Req 5 — Kareem #3): Facility Types & Compliance Risk Hotspots
    # =======================================================================
    fig, ax = plt.subplots(figsize=(13.4, 6.0))
    fig.subplots_adjust(top=0.77)

    short_cat = {
        "Primary Care Units": "Primary Care Units",
        "Hospitals": "Hospitals",
        "Pharmacies": "Pharmacies",
        "Day Surgery / Medical Centers": "Day Surgery / Med. Centers",
        "Laboratories": "Laboratories",
        "Private Clinics": "Private Clinics",
        "Radiology Centers": "Radiology Centers",
    }
    top7_cats = df["category_label"].value_counts().head(7).index.tolist()
    sub_cat = df[df["category_label"].isin(top7_cats)]
    cat_n = sub_cat["category_label"].value_counts()
    ct_cat = pd.crosstab(sub_cat["category_label"], simple_tier.loc[sub_cat.index], normalize="index") * 100.0
    ct_cat = ct_cat.reindex(columns=SIMPLE_ORDER, fill_value=0.0)
    ct_cat = ct_cat.loc[cat_n.index[::-1]]

    yc = np.arange(len(ct_cat))
    l_acc = np.zeros(len(ct_cat))
    for t in SIMPLE_ORDER:
        vals = ct_cat[t].values
        ax.barh(yc, vals, left=l_acc, color=SIMPLE_COLORS[t], height=0.60)
        for i, v in enumerate(vals):
            if v >= 8.0:
                ax.text(l_acc[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                        color="white", fontweight="bold", fontsize=9.2)
        l_acc += vals

    # Crisp right-side risk badge for every category
    for i, cat in enumerate(ct_cat.index):
        adv_v = ct_cat.loc[cat, "Adverse (Refused / Expired)"]
        if adv_v >= 20:
            txt = f"HIGH RISK: {adv_v:.1f}% Adverse"
            col = PALETTE["refused"]
        else:
            txt = f"{adv_v:.1f}% Adverse"
            col = PALETTE["muted"]
        ax.text(101.8, i, txt, va="center", fontsize=9.0, fontweight="bold", color=col)

    ax.set_yticks(yc)
    ax.set_yticklabels([f"{short_cat.get(c, c)} (n={cat_n[c]})" for c in ct_cat.index], fontsize=9.8)
    ax.set_xlim(0, 129)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of Category Facilities (%)")
    ax.legend(handles=simple_handles, loc="upper center", bbox_to_anchor=(0.45, 1.11), ncol=4, fontsize=9.0, frameon=True)

    fig.suptitle(
        "Which Facility Types Struggle Most? Labs (39.4%) & Radiology (28.6%) Lead Adverse Outcomes",
        fontsize=13.8, fontweight="bold", color=PALETTE["navy"], y=0.97,
    )
    fig.text(
        0.5, 0.905,
        "Key Policy Pattern: Only Primary Care & Hospitals receive Conditional Accreditation (0% for all other types — strict pass/fail)",
        ha="center", fontsize=9.8, color=PALETTE["muted"],
    )
    fig.text(
        0.01, -0.03,
        "Source: GAHAR Public Facilities Registry API (Egypt)  |  n = 1,144 facilities  |  Snapshot: Dec 2026  |  Req 5 EDA (#3 of 4) — Top 7 categories cover 99.1% of registry",
        fontsize=8.2, color=PALETTE["muted"], style="italic",
    )
    saved.append(_save(fig, "06_facility_types_and_risk_hotspots.png"))

    # =======================================================================
    # CHART 07 (Req 5 — Kareem #4): Growth (2019–2026) & 2027 Renewal Wave
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 5.7), gridspec_kw={"width_ratios": [1.0, 1.25]})
    fig.subplots_adjust(wspace=0.26, top=0.83)

    # Panel A: Annual Registrations (Public vs Private) 2019–2026
    reg_df = df.dropna(subset=["registration_year"]).copy()
    reg_df["registration_year"] = reg_df["registration_year"].astype(int)
    yrs = sorted(reg_df["registration_year"].unique())
    ct_m = pd.crosstab(reg_df["registration_year"], reg_df["sector_macro"]).reindex(yrs, fill_value=0)
    pub_v = ct_m["Public / State"].values
    prv_v = ct_m["Private / Enterprise"].values

    ax1.bar(yrs, pub_v, color=PALETTE["navy"], width=0.60, label="Public / State")
    ax1.bar(yrs, prv_v, bottom=pub_v, color=PALETTE["conditional"], width=0.60, label="Private / Enterprise")
    for yr, p1, p2 in zip(yrs, pub_v, prv_v):
        ax1.text(yr, p1 + p2 + 7, f"{p1 + p2}", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=PALETTE["text"])
    ax1.annotate(
        "2026 Surge:\n362 total (11.7× vs 2019)\nPrivate jumped +168%!",
        xy=(2026, 362), xytext=(2020.4, 305),
        arrowprops=dict(arrowstyle="->", color=PALETTE["conditional"], lw=1.4),
        fontsize=8.9, fontweight="bold", color="#92400E",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#FFFBEB", edgecolor="#FDE68A"),
    )
    ax1.set_ylim(0, 425)
    ax1.set_xticks(yrs)
    ax1.set_xlabel("Registration Year")
    ax1.set_ylabel("New Registered Facilities")
    ax1.set_title("A. Annual Registration Growth (2019–2026)", loc="left", fontsize=11.5, pad=10)
    ax1.legend(loc="upper left", fontsize=8.8)

    # Panel B: Quarterly Re-Accreditation Wave (2026Q1–2029Q4)
    acc_q = df[df["is_accredited_any"] & df["reaccreditation_quarter"].notna()].copy()
    q_range = [f"{y}Q{q}" for y in range(2026, 2030) for q in range(1, 5)]
    ct_q = pd.crosstab(acc_q["reaccreditation_quarter"], acc_q["accreditation_tier"]).reindex(index=q_range, fill_value=0)
    cond_q = ct_q.get("Conditional Accreditation", pd.Series(0, index=q_range)).values
    full_q = ct_q.get("Full Accreditation", pd.Series(0, index=q_range)).values
    tot_q = cond_q + full_q
    xq = np.arange(len(q_range))

    ax2.bar(xq, cond_q, color=PALETTE["conditional"], width=0.66, label="Conditional Renewals (1-yr cycle)")
    ax2.bar(xq, full_q, bottom=cond_q, color=PALETTE["full"], width=0.66, label="Full Renewals (3-yr cycle)")
    for i, t in enumerate(tot_q):
        if t > 0:
            col = PALETTE["refused"] if q_range[i] == "2027Q2" else PALETTE["text"]
            ax2.text(i, t + 3, str(t), ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=col)
    ax2.axvspan(3.5, 7.5, color=PALETTE["refused"], alpha=0.07, zorder=0)
    ax2.annotate(
        "2027 Renewal Wave:\n492 facilities due in 2027\nPeak: 166 in Q2 (3.5× normal)\n+ 142 already overdue!",
        xy=(5, 166), xytext=(8.2, 134),
        arrowprops=dict(arrowstyle="->", color=PALETTE["refused"], lw=1.4),
        fontsize=8.7, fontweight="bold", color=PALETTE["refused"],
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#FEF2F2", edgecolor="#FECACA"),
    )
    ax2.set_xticks(xq)
    ax2.set_xticklabels(q_range, rotation=40, ha="right", fontsize=8.5)
    ax2.set_ylim(0, 205)
    ax2.set_xlabel("Scheduled Re-Accreditation Quarter")
    ax2.set_ylabel("Accredited Facilities Due")
    ax2.set_title("B. Quarterly Renewal Workload (2026–2029)", loc="left", fontsize=11.5, pad=10)
    ax2.legend(loc="upper right", fontsize=8.4)

    fig.suptitle(
        "When Did Accreditation Grow & What's Coming Next? 11.7× Expansion Leading Into a 2027 Renewal Surge",
        fontsize=13.6, fontweight="bold", color=PALETTE["navy"], y=0.98,
    )
    fig.text(
        0.01, -0.10,
        "Source: GAHAR Public Facilities Registry API (Egypt)  |  n = 1,144 facilities  |  Snapshot: Dec 2026  |  Req 5 EDA (#4 of 4) — Panel A excludes 24 rows missing registrationDate; Panel B shows accredited facilities",
        fontsize=8.2, color=PALETTE["muted"], style="italic",
    )
    saved.append(_save(fig, "07_growth_and_2027_renewal_wave.png"))

    return saved


def main() -> None:
    raw_df = pd.read_csv(RAW_CSV)
    df = prepare_gahar_data(RAW_CSV, PROCESSED_CSV)
    stats_res = run_statistical_tests(df)
    charts = generate_all_visualizations(raw_df, df, stats_res)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    summary_path = REPORTS_DIR / "statistical_summary.json"
    summary_path.write_text(json.dumps(stats_res, indent=2), encoding="utf-8")

    print(f"Generated {len(charts)} publication-grade charts in {VIZ_DIR}")
    print(f"Saved statistical summary -> {summary_path}")


if __name__ == "__main__":
    main()
