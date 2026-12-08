"""Unified statistical analytics & publication-grade visualization pipeline for GAHAR.

Generates:
  - Diagnostic audit charts (01–03) for Requirement 2 (Data Understanding & Quality)
  - Executive EDA & Visualization suite (04–10) for Requirement 5 (Member 4: Kareem Alaa)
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
    """Generate upgraded diagnostic charts (01–03) and executive EDA showcase (04–10)."""
    _configure_style()
    saved: list[Path] = []

    # Remove legacy inconsistent chart filenames if present from v0
    for stale in [
        "04_accreditation_tier_by_sector.png",
        "05_top_governorates_uhis_highlight.png",
        "06_reaccreditation_pipeline_2025_2029.png",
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

    # =======================================================================
    # CHART 04 (Req 5 — Kareem #1): National Funnel & The Curative Paradox
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.2, 6.8), gridspec_kw={"width_ratios": [0.92, 1.38]})
    fig.subplots_adjust(wspace=0.56, top=0.84)

    # Left: Overall Accreditation Tier Horizontal Breakdown
    tier_counts = df["accreditation_tier"].value_counts().reindex(TIER_ORDER).fillna(0).astype(int)
    t_rev = tier_counts.iloc[::-1]
    t_cols = [TIER_COLORS[t] for t in t_rev.index]
    bars1 = ax1.barh(t_rev.index, t_rev.values, color=t_cols, height=0.58)
    for bar, cnt in zip(bars1, t_rev.values):
        ax1.text(cnt + 12, bar.get_y() + bar.get_height() / 2, f"{cnt:,} ({cnt/len(df)*100:.1f}%)",
                 va="center", fontsize=9.0, fontweight="bold", color=PALETTE["text"])
    ax1.set_xlim(0, 825)
    ax1.set_xlabel("Number of Facilities")
    ax1.set_title("A. National Accreditation Outcomes (n = 1,144)", loc="left", fontsize=11.3, pad=10)
    ax1.text(
        0.34, 0.11,
        "87.8% Accredited Overall\n(55.2% Full + 32.5% Conditional)\n10.7% Adverse (Refused / Expired)",
        transform=ax1.transAxes,
        fontsize=8.6,
        fontweight="bold",
        color=PALETTE["navy"],
        bbox=dict(boxstyle="round,pad=0.48", facecolor=PALETTE["bg_tint"], edgecolor="#CBD5E1"),
    )

    # Right: Granular Administrative Entity Comparison (n >= 5) — Exposes EHA vs MOH Paradox!
    short_ent = {
        "Egypt Healthcare Authority (EHA)": "Healthcare Authority (EHA)",
        "Ministry of Health (MOH)": "Ministry of Health (MOH)",
        "Private Sector": "Private Sector",
        "University Hospitals": "University Hospitals",
        "Specialized Medical Centers (SMC)": "Specialized Med. Centers",
        "Armed Forces (Military)": "Armed Forces (Military)",
        "Civil Society / NGOs": "Civil Society / NGOs",
        "Ministry of Interior (Police)": "Interior / Police",
        "Health Insurance Org. (HIO)": "Health Ins. Org. (HIO)",
        "Teaching Hospitals (GOTHI)": "Teaching Hosp. (GOTHI)",
        "Suez Canal Authority": "Suez Canal Authority",
    }
    ent_counts = df["entity_en"].value_counts()
    major_entities = ent_counts[ent_counts >= 5].index.tolist()
    ct_ent = pd.crosstab(df.loc[df["entity_en"].isin(major_entities), "entity_en"],
                         df.loc[df["entity_en"].isin(major_entities), "accreditation_tier"],
                         normalize="index") * 100.0
    ct_ent = ct_ent.reindex(columns=TIER_ORDER, fill_value=0.0)
    ct_ent["__n__"] = ent_counts.loc[ct_ent.index]
    ct_ent = ct_ent.sort_values("Full Accreditation", ascending=True)

    y_e = np.arange(len(ct_ent))
    left_acc = np.zeros(len(ct_ent))
    for tier in TIER_ORDER:
        vals = ct_ent[tier].values
        ax2.barh(y_e, vals, left=left_acc, color=TIER_COLORS[tier], height=0.64, label=tier)
        for i, v in enumerate(vals):
            if v >= 11.0:
                ax2.text(left_acc[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                         color="white", fontweight="bold", fontsize=8.3)
        left_acc += vals

    y_labels = [f"{short_ent.get(name, name)} (n={int(n)})" for name, n in zip(ct_ent.index, ct_ent["__n__"])]
    ax2.set_yticks(y_e)
    ax2.set_yticklabels(y_labels, fontsize=8.9)
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Share of Entity Facilities (%)")
    ax2.set_title("B. The 'Curative' Paradox: EHA (85% Full) vs. MOH (91% Conditional)", loc="left", fontsize=11.3, pad=10)

    tier_handles = [mpatches.Patch(color=TIER_COLORS[t], label=t) for t in TIER_ORDER]
    fig.legend(handles=tier_handles, loc="upper center", bbox_to_anchor=(0.52, 0.935), ncol=5, fontsize=8.7, frameon=True)

    fig.suptitle(
        "Accreditation Funnel & Entity Performance: Granular Analysis Exposes Hidden EHA vs. MOH Divide",
        fontsize=13.8, fontweight="bold", color=PALETTE["navy"], y=0.985,
    )
    _add_footer(fig, "Req 5 EDA — Entities with n >= 5 shown (remaining 4 rows: Public Enterprise 2, Railways 1, Sovereign 1)")
    saved.append(_save(fig, "04_accreditation_funnel_and_entity_paradox.png"))

    # =======================================================================
    # CHART 05 (Req 5 — Kareem #2): Geographic Equity & UHIS Readiness
    # =======================================================================
    fig = plt.figure(figsize=(15.4, 7.0))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.32, 1.0], height_ratios=[1.0, 1.05], wspace=0.38, hspace=0.44)
    ax1 = fig.add_subplot(gs[:, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 1])

    # Left: Top 16 Governorates colored by Region Group + Full Accreditation % badge
    gov_agg = (
        df[df["governorate_clean"] != "unspecified"]
        .groupby(["governorate_label", "region_group"])
        .agg(
            total=("id", "count"),
            full_pct=("accreditation_tier", lambda s: (s == "Full Accreditation").mean() * 100.0),
        )
        .reset_index()
        .sort_values("total", ascending=False)
        .head(16)
        .sort_values("total", ascending=True)
    )
    cols_g = [REGION_COLORS[r] for r in gov_agg["region_group"]]
    ax1.barh(gov_agg["governorate_label"], gov_agg["total"], color=cols_g, height=0.66)
    for i, r in enumerate(gov_agg.itertuples()):
        ax1.text(r.total + 2.2, i, f"{r.total}  (Full: {r.full_pct:.0f}%)",
                 va="center", fontsize=8.4, fontweight="bold", color=PALETTE["text"])
    ax1.set_xlim(0, 198)
    ax1.set_xlabel("Registered Facilities")
    ax1.set_title("A. Top 16 Governorates by Volume & Full-Accreditation Share", loc="left", fontsize=11.2)
    reg_handles = [mpatches.Patch(color=REGION_COLORS[r], label=r) for r in REGION_ORDER]
    ax1.legend(handles=reg_handles, loc="lower right", fontsize=8.5)

    # Top-Right: Cumulative Concentration Curve across all 27 Governorates
    all_govs = df[df["governorate_clean"] != "unspecified"]["governorate_label"].value_counts()
    cum_pct = np.cumsum(all_govs.values) / all_govs.sum() * 100.0
    ranks = np.arange(1, len(all_govs) + 1)
    ax2.plot(ranks, cum_pct, marker="o", ms=3.8, lw=2.3, color=PALETTE["navy"], label="Actual Concentration")
    ax2.plot([1, 27], [100 / 27, 100], ls="--", lw=1.3, color=PALETTE["unspecified"], label="Equal Distribution Line")
    ax2.fill_between(ranks, np.linspace(100 / 27, 100, 27), cum_pct, color=PALETTE["uhis_teal"], alpha=0.14)
    ax2.scatter([6, 10], [cum_pct[5], cum_pct[9]], color=PALETTE["refused"], zorder=5, s=42)
    ax2.annotate(f"Top 6 Govs = {cum_pct[5]:.1f}%", xy=(6, cum_pct[5]), xytext=(9.5, 42),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["refused"], lw=1.1), fontsize=8.4, fontweight="bold", color=PALETTE["refused"])
    ax2.annotate(f"Top 10 = {cum_pct[9]:.1f}%", xy=(10, cum_pct[9]), xytext=(14.5, 62),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["navy"], lw=1.0), fontsize=8.4, fontweight="bold", color=PALETTE["navy"])
    ax2.set_xlim(1, 27)
    ax2.set_ylim(0, 106)
    ax2.set_xlabel("Governorate Rank (1 = Ismailia → 27 = Red Sea)")
    ax2.set_ylabel("Cumulative Facilities (%)")
    ax2.set_title("B. National Concentration Curve (27 Governorates)", loc="left", fontsize=11.0)
    ax2.legend(loc="lower right", fontsize=8.0)

    # Bottom-Right: Regional Group Accreditation Mix (%)
    reg_sub = df[df["region_group"].isin(REGION_ORDER)]
    reg_ct = pd.crosstab(reg_sub["region_group"], reg_sub["accreditation_tier"], normalize="index") * 100.0
    reg_ct = reg_ct.reindex(index=REGION_ORDER[::-1], columns=TIER_ORDER, fill_value=0.0)
    yr_p = np.arange(len(reg_ct))
    l_acc = np.zeros(len(reg_ct))
    for tier in TIER_ORDER:
        vals = reg_ct[tier].values
        ax3.barh(yr_p, vals, left=l_acc, color=TIER_COLORS[tier], height=0.56, label=tier)
        for i, v in enumerate(vals):
            if v >= 9.0:
                ax3.text(l_acc[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                         color="white", fontweight="bold", fontsize=8.5)
        l_acc += vals
    reg_n = reg_sub["region_group"].value_counts()
    ax3.set_yticks(yr_p)
    ax3.set_yticklabels([f"{r}\n(n={reg_n[r]})" for r in reg_ct.index], fontsize=8.5)
    ax3.set_xlim(0, 100)
    ax3.set_xlabel("Accreditation Mix (%)")
    ax3.set_title("C. Accreditation Quality Gap by Region (χ²=371.1, V=0.33)", loc="left", fontsize=10.8)
    ax3.legend(loc="upper center", bbox_to_anchor=(0.48, -0.27), ncol=3, fontsize=7.6)

    fig.suptitle(
        "Geographic Equity & UHIS Readiness: 6 Phase 1 Governorates Hold 48.4% of Volume & 79.6% Full Accreditation",
        fontsize=13.5, fontweight="bold", color=PALETTE["navy"], y=0.98,
    )
    fig.text(0.01, -0.07, "Source: GAHAR Public Facilities Registry API (Egypt)  |  n = 1,144 facilities  |  Snapshot: Dec 2026  |  Req 5 EDA — Bottom 10 governorates = 11.3% (129); Red Sea (3), New Valley (4)",
             fontsize=8.2, color=PALETTE["muted"], style="italic")
    saved.append(_save(fig, "05_governorate_coverage_and_uhis_equity.png"))

    # =======================================================================
    # CHART 06 (Req 5 — Kareem #3): Facility Category Outcomes & Risk Hotspots
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 6.5), gridspec_kw={"width_ratios": [1.30, 0.98]})
    fig.subplots_adjust(wspace=0.46, top=0.83)

    short_cat = {
        "Primary Care Units": "Primary Care Units",
        "Hospitals": "Hospitals",
        "Pharmacies": "Pharmacies",
        "Day Surgery / Medical Centers": "Day Surgery / Med. Ctrs",
        "Laboratories": "Laboratories",
        "Private Clinics": "Private Clinics",
        "Radiology Centers": "Radiology Centers",
        "Physical Therapy Centers": "Physical Therapy",
        "Convalescence / Long-Term Care": "Convalescence / LTC",
    }
    cat_n = df["category_label"].value_counts()
    ct_cat = pd.crosstab(df["category_label"], df["accreditation_tier"], normalize="index") * 100.0
    ct_cat = ct_cat.reindex(index=cat_n.index[::-1], columns=TIER_ORDER, fill_value=0.0)
    yc = np.arange(len(ct_cat))
    l_acc = np.zeros(len(ct_cat))
    for tier in TIER_ORDER:
        vals = ct_cat[tier].values
        ax1.barh(yc, vals, left=l_acc, color=TIER_COLORS[tier], height=0.64, label=tier)
        for i, v in enumerate(vals):
            if v >= 10.0:
                ax1.text(l_acc[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                         color="white", fontweight="bold", fontsize=8.3)
        l_acc += vals
    ax1.set_yticks(yc)
    ax1.set_yticklabels([f"{short_cat.get(c, c)} (n={cat_n[c]})" for c in ct_cat.index], fontsize=9.0)
    ax1.set_xlim(0, 100)
    ax1.set_xlabel("Share of Category Facilities (%)")
    ax1.set_title("A. Outcome Composition by Category (χ²=403.8, V=0.35)", loc="left", fontsize=11.2, pad=10)

    # Right: Adverse Outcome Rate (Refused + Expired) Lollipop Chart
    adv = (ct_cat["Refused / Suspended"] + ct_cat["Expired / Cancelled"]).sort_values(ascending=True)
    ya = np.arange(len(adv))
    l_cols = [PALETTE["refused"] if v >= 20 else (PALETTE["conditional"] if v >= 10 else PALETTE["slate_blue"]) for v in adv.values]
    ax2.hlines(ya, 0, adv.values, color=l_cols, lw=2.6)
    ax2.scatter(adv.values, ya, color=l_cols, s=72, zorder=4)
    for i, (cat_name, v) in enumerate(adv.items()):
        ax2.text(v + 1.4, i, f"{v:.1f}%", va="center", fontsize=8.8, fontweight="bold", color=l_cols[i])
    ax2.set_yticks(ya)
    ax2.set_yticklabels([short_cat.get(c, c) for c in adv.index], fontsize=8.8)
    ax2.set_xlim(0, 48)
    ax2.set_xlabel("Adverse Outcome Rate: Refused + Expired (%)")
    ax2.set_title("B. Compliance Risk Hotspots Across Categories", loc="left", fontsize=11.2, pad=10)
    ax2.text(
        0.34, 0.14,
        "Structural Rule Discovered:\n"
        "• ONLY Primary Care & Hospitals\n"
        "  receive Conditional Accreditation\n"
        "• Labs (39.4%) & Radiology (28.6%)\n"
        "  lead all adverse outcomes",
        transform=ax2.transAxes,
        fontsize=8.4,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#FEF2F2", edgecolor="#FECACA"),
    )

    tier_handles = [mpatches.Patch(color=TIER_COLORS[t], label=t) for t in TIER_ORDER]
    fig.legend(handles=tier_handles, loc="upper center", bbox_to_anchor=(0.50, 0.935), ncol=5, fontsize=8.7, frameon=True)

    fig.suptitle(
        "Facility Category Outcomes: Binary Pass/Fail Outside Hospitals & Primary Care Exposes Lab/Radiology Risk",
        fontsize=13.4, fontweight="bold", color=PALETTE["navy"], y=0.985,
    )
    _add_footer(fig, "Req 5 EDA — Adverse Rate = Refused / Suspended + Expired / Cancelled")
    saved.append(_save(fig, "06_facility_category_outcomes_matrix.png"))

    # =======================================================================
    # CHART 07 (Req 5 — Kareem #4): Registration Growth 2019–2026 & Pivot
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.6))
    fig.subplots_adjust(wspace=0.24)

    reg_df = df.dropna(subset=["registration_year"]).copy()
    reg_df["registration_year"] = reg_df["registration_year"].astype(int)
    yrs = sorted(reg_df["registration_year"].unique())

    # Left: Stacked Bar UHIS Phase 1 vs Non-UHIS Expansion
    ct_u = pd.crosstab(reg_df["registration_year"], reg_df["is_uhis_phase1"]).reindex(yrs, fill_value=0)
    u_true = ct_u[True].values
    u_false = ct_u[False].values
    ax1.bar(yrs, u_true, color=PALETTE["uhis_teal"], width=0.62, label="UHIS Phase 1 (6 Govs)")
    ax1.bar(yrs, u_false, bottom=u_true, color=PALETTE["navy"], width=0.62, label="Non-UHIS Governorates (21 Govs)")
    for yr, t_v, f_v in zip(yrs, u_true, u_false):
        tot = t_v + f_v
        ax1.text(yr, tot + 7, f"{tot}", ha="center", va="bottom", fontsize=9.0, fontweight="bold", color=PALETTE["text"])
    ax1.annotate("2025–2026 Pivot:\n68.4% of new entries\nare Non-UHIS!", xy=(2025.5, 290), xytext=(2020.4, 295),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["navy"], lw=1.2), fontsize=8.8, fontweight="bold", color=PALETTE["navy"],
                 bbox=dict(boxstyle="round,pad=0.4", facecolor=PALETTE["bg_tint"], edgecolor="#CBD5E1"))
    ax1.set_ylim(0, 415)
    ax1.set_xticks(yrs)
    ax1.set_xlabel("Registration Year")
    ax1.set_ylabel("New Registered Facilities")
    ax1.set_title("A. Geographic Expansion Pivot (31 in 2019 → 362 in 2026)", loc="left", fontsize=11.0)
    ax1.legend(loc="upper left", fontsize=8.5)

    # Right: Public vs Private Growth Trajectories
    ct_m = pd.crosstab(reg_df["registration_year"], reg_df["sector_macro"]).reindex(yrs, fill_value=0)
    ax2.plot(yrs, ct_m["Public / State"], marker="o", ms=6.5, lw=2.5, color=PALETTE["slate_blue"], label="Public / State Facilities")
    ax2.plot(yrs, ct_m["Private / Enterprise"], marker="s", ms=6.5, lw=2.5, color=PALETTE["conditional"], label="Private / Enterprise Facilities")
    for yr in [2019, 2023, 2025, 2026]:
        ax2.text(yr, ct_m.loc[yr, "Public / State"] + 9, str(ct_m.loc[yr, "Public / State"]), ha="center", fontsize=8.5, fontweight="bold", color=PALETTE["slate_blue"])
        if yr == 2019:
            ax2.text(yr + 0.25, ct_m.loc[yr, "Private / Enterprise"] - 3, str(ct_m.loc[yr, "Private / Enterprise"]), ha="left", fontsize=8.5, fontweight="bold", color="#B45309")
        else:
            off = -18 if yr == 2026 else 9
            ax2.text(yr, ct_m.loc[yr, "Private / Enterprise"] + off, str(ct_m.loc[yr, "Private / Enterprise"]), ha="center", fontsize=8.5, fontweight="bold", color="#B45309")
    ax2.annotate("Private Surge:\n+168% YoY in 2026\n(68 → 182)", xy=(2026, 182), xytext=(2022.4, 195),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["conditional"], lw=1.3), fontsize=8.8, fontweight="bold", color="#B45309",
                 bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFFBEB", edgecolor="#FDE68A"))
    ax2.set_ylim(0, 245)
    ax2.set_xticks(yrs)
    ax2.set_xlabel("Registration Year")
    ax2.set_ylabel("Annual Facilities Registered")
    ax2.set_title("B. Public vs. Private Registration Surge (Private Reaches Parity)", loc="left", fontsize=11.0)
    ax2.legend(loc="upper left", fontsize=8.5)

    fig.suptitle(
        "Accreditation Growth Trajectory (2019–2026): 11.7× Scale-Up Driven by Non-UHIS & Private Expansion",
        fontsize=13.5, fontweight="bold", color=PALETTE["navy"], y=1.01,
    )
    _add_footer(fig, "Req 5 EDA — Excludes 24 facilities with missing registrationDate")
    saved.append(_save(fig, "07_registration_growth_and_uhis_expansion.png"))

    # =======================================================================
    # CHART 08 (Req 5 — Kareem #5): 2026–2029 Quarterly Renewal Tsunami
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.8), gridspec_kw={"width_ratios": [1.45, 0.88]})
    fig.subplots_adjust(wspace=0.24)

    acc_q = df[df["is_accredited_any"] & df["reaccreditation_quarter"].notna()].copy()
    q_range = [f"{y}Q{q}" for y in range(2026, 2030) for q in range(1, 5)]
    ct_q = pd.crosstab(acc_q["reaccreditation_quarter"], acc_q["accreditation_tier"]).reindex(index=q_range, fill_value=0)
    cond_q = ct_q.get("Conditional Accreditation", pd.Series(0, index=q_range)).values
    full_q = ct_q.get("Full Accreditation", pd.Series(0, index=q_range)).values
    xq = np.arange(len(q_range))

    ax1.bar(xq, cond_q, color=PALETTE["conditional"], width=0.68, label="Conditional Accreditation Renewals (1-yr cycle)")
    ax1.bar(xq, full_q, bottom=cond_q, color=PALETTE["full"], width=0.68, label="Full Accreditation Renewals (3-yr cycle)")
    tot_q = cond_q + full_q
    for i, t in enumerate(tot_q):
        if t > 0:
            ax1.text(i, t + 3, str(t), ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=PALETTE["text"])
    ax1.axvspan(3.5, 7.5, color=PALETTE["refused"], alpha=0.07, zorder=0)
    ax1.annotate("2027 Renewal Tsunami:\n420 facilities in Q1–Q3 2027\n(Peak: 166 in Q2 2027 = 3.5× steady state)",
                 xy=(5, 166), xytext=(8.0, 148),
                 arrowprops=dict(arrowstyle="->", color=PALETTE["refused"], lw=1.3),
                 fontsize=8.6, fontweight="bold", color=PALETTE["refused"],
                 bbox=dict(boxstyle="round,pad=0.45", facecolor="#FEF2F2", edgecolor="#FECACA"))
    ax1.set_xticks(xq)
    ax1.set_xticklabels(q_range, rotation=40, ha="right", fontsize=8.4)
    ax1.set_ylim(0, 198)
    ax1.set_ylabel("Accredited Facilities Due for Renewal")
    ax1.set_title("A. Quarterly Re-Accreditation Workload (2026Q1–2029Q4)", loc="left", fontsize=11.2)
    ax1.legend(loc="upper right", fontsize=8.3)

    # Right: Annual Pipeline (2025–2029) across ALL tiers + Overdue Callout
    yr_pipe = df[df["reaccreditation_year"].between(2025, 2029)].copy()
    yr_pipe["reaccreditation_year"] = yr_pipe["reaccreditation_year"].astype(int)
    ct_y = pd.crosstab(yr_pipe["reaccreditation_year"], yr_pipe["accreditation_tier"]).reindex(index=[2025, 2026, 2027, 2028, 2029], columns=TIER_ORDER, fill_value=0)
    xy = np.arange(5)
    b_acc = np.zeros(5)
    for tier in TIER_ORDER:
        vals = ct_y[tier].values
        ax2.bar(xy, vals, bottom=b_acc, color=TIER_COLORS[tier], width=0.58, label=tier)
        b_acc += vals
    for i, t in enumerate(b_acc):
        ax2.text(i, t + 9, f"{int(t)}", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=PALETTE["navy"])
    ax2.set_xticks(xy)
    ax2.set_xticklabels(["2025", "2026", "2027", "2028", "2029"])
    ax2.set_ylim(0, 600)
    ax2.set_xlabel("Scheduled Re-Accreditation Year")
    ax2.set_ylabel("Total Facilities Scheduled")
    ax2.set_title("B. Annual Pipeline & Overdue Backlog", loc="left", fontsize=11.2)
    ax2.text(
        0.03, 0.65,
        "Overdue Alert (Dec 2026):\n"
        "• 142 accredited facilities\n"
        "  (87 Cond. + 55 Full)\n"
        "  already past-due!",
        transform=ax2.transAxes,
        fontsize=7.8,
        fontweight="bold",
        color="#92400E",
        bbox=dict(boxstyle="round,pad=0.38", facecolor="#FFFBEB", edgecolor="#FDE68A"),
    )

    fig.suptitle(
        "Re-Accreditation Workload Forecast: 492 Facilities Due in 2027 Create an Acute Q1–Q3 Audit Bottleneck",
        fontsize=13.4, fontweight="bold", color=PALETTE["navy"], y=1.01,
    )
    _add_footer(fig, "Req 5 EDA — Panel A includes currently accredited (Full + Conditional); Panel B shows all tiers")
    saved.append(_save(fig, "08_reaccreditation_pipeline_2026_2029.png"))

    # =======================================================================
    # CHART 09 (Req 5 — Kareem #6): Cycle Validity & Standards Editions
    # =======================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.8), gridspec_kw={"width_ratios": [1.05, 1.1]})
    fig.subplots_adjust(wspace=0.26)

    vd = df.dropna(subset=["accreditation_validity_days"])
    tiers_v = ["Full Accreditation", "Conditional Accreditation", "Expired / Cancelled", "Refused / Suspended"]
    v_data = [vd.loc[vd["accreditation_tier"] == t, "accreditation_validity_days"].values for t in tiers_v]
    vp = ax1.violinplot(v_data, showmeans=False, showmedians=False, widths=0.70)
    for body, t in zip(vp["bodies"], tiers_v):
        body.set_facecolor(TIER_COLORS[t])
        body.set_alpha(0.28)
        body.set_edgecolor(TIER_COLORS[t])
    bp = ax1.boxplot(v_data, widths=0.25, patch_artist=True, showfliers=True,
                     flierprops=dict(marker="o", ms=3.2, alpha=0.45, markerfacecolor=PALETTE["muted"]),
                     medianprops=dict(color=PALETTE["navy"], lw=2.2))
    for box, t in zip(bp["boxes"], tiers_v):
        box.set_facecolor(TIER_COLORS[t])
        box.set_alpha(0.85)
    for i, vals in enumerate(v_data, start=1):
        med = np.median(vals)
        ax1.text(i + 0.16, med + 25, f"Med: {med:.0f}d", fontsize=8.3, fontweight="bold", color=PALETTE["navy"])
    ax1.axhline(365, ls=":", lw=1.1, color=PALETTE["muted"], label="1-Year / 3-Year Marks")
    ax1.axhline(1095, ls=":", lw=1.1, color=PALETTE["muted"])
    ax1.set_xticks([1, 2, 3, 4])
    ax1.set_xticklabels(["Full\nAcc.", "Conditional\nAcc.", "Expired /\nCancelled", "Refused /\nSuspended"], fontsize=9.0)
    ax1.set_ylim(0, 1580)
    ax1.set_ylabel("Accreditation Validity Duration (Days)")
    ax1.set_title("A. Cycle Length by Tier (Mann-Whitney p=5.1e-154)", loc="left", fontsize=11.0)

    # Right: Standards Edition Year (2021, 2022, 2025, 2026) Outcome Composition
    ed_df = df.dropna(subset=["yearOfIssue_clean"]).copy()
    ed_df["yearOfIssue_clean"] = ed_df["yearOfIssue_clean"].astype(int)
    ed_yrs = sorted(ed_df["yearOfIssue_clean"].unique())
    ed_n = ed_df["yearOfIssue_clean"].value_counts()
    ct_ed = pd.crosstab(ed_df["yearOfIssue_clean"], ed_df["accreditation_tier"], normalize="index") * 100.0
    ct_ed = ct_ed.reindex(index=ed_yrs, columns=TIER_ORDER, fill_value=0.0)
    xe = np.arange(len(ed_yrs))
    b_acc = np.zeros(len(ed_yrs))
    for tier in TIER_ORDER:
        vals = ct_ed[tier].values
        ax2.bar(xe, vals, bottom=b_acc, color=TIER_COLORS[tier], width=0.56, label=tier)
        for i, v in enumerate(vals):
            if v >= 9.0:
                ax2.text(i, b_acc[i] + v / 2, f"{v:.0f}%", ha="center", va="center",
                         color="white", fontweight="bold", fontsize=8.8)
        b_acc += vals
    ax2.set_xticks(xe)
    ax2.set_xticklabels([f"{y}\n(n={ed_n[y]})" for y in ed_yrs], fontsize=9.2)
    ax2.set_ylim(0, 118)
    ax2.set_yticks([0, 25, 50, 75, 100])
    ax2.set_ylabel("Share of Facilities (%)")
    ax2.set_xlabel("GAHAR Standards Edition Year (yearOfIssue)")
    ax2.set_title("B. Outcomes by Standards Edition (χ²=501.5, V=0.39)", loc="left", fontsize=11.0)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, 1.01), ncol=3, fontsize=7.8)

    fig.suptitle(
        "Cycle Validity & Standards Editions: 3-Year Full vs. 1-Year Conditional Cycles & 2025 Edition Surge",
        fontsize=13.4, fontweight="bold", color=PALETTE["navy"], y=1.01,
    )
    _add_footer(fig, "Req 5 EDA — 2025 standards edition accounts for 325 of 372 Conditional Accreditations (87.4%)")
    saved.append(_save(fig, "09_validity_cycles_and_standards_editions.png"))

    # =======================================================================
    # CHART 10 (Req 5 — Kareem #7): Governorate × Facility Category Heatmap
    # =======================================================================
    fig, ax = plt.subplots(figsize=(13.6, 6.4))
    top12_g = df[df["governorate_clean"] != "unspecified"]["governorate_label"].value_counts().head(12).index.tolist()
    top7_c = df["category_label"].value_counts().head(7).index.tolist()
    short_c = {
        "Primary Care Units": "Primary Care",
        "Hospitals": "Hospitals",
        "Pharmacies": "Pharmacies",
        "Day Surgery / Medical Centers": "Day Surgery /\nMed. Centers",
        "Laboratories": "Laboratories",
        "Private Clinics": "Private\nClinics",
        "Radiology Centers": "Radiology\nCenters",
    }
    mat = pd.crosstab(df["governorate_label"], df["category_label"]).reindex(index=top12_g, columns=top7_c, fill_value=0)
    # Color scale by row-normalized share so smaller governorates' specialization is crystal clear, while annotating EXACT counts!
    mat_pct = mat.div(mat.sum(axis=1), axis=0) * 100.0

    im = ax.imshow(mat_pct.values, aspect="auto", cmap="YlGnBu", vmin=0, vmax=75)
    ax.set_xticks(range(len(top7_c)))
    ax.set_xticklabels([short_c[c] for c in top7_c], fontsize=9.5, fontweight="bold")
    uhis_labels = set(df.loc[df["is_uhis_phase1"], "governorate_label"])
    y_lbls = [f"{g}  ★" if g in uhis_labels else g for g in top12_g]
    ax.set_yticks(range(len(top12_g)))
    ax.set_yticklabels(y_lbls, fontsize=9.5)
    ax.grid(False)

    for i in range(len(top12_g)):
        for j in range(len(top7_c)):
            cnt = mat.iloc[i, j]
            pct = mat_pct.iloc[i, j]
            tcol = "white" if pct >= 42 else PALETTE["text"]
            lbl = f"{cnt}\n({pct:.0f}%)" if cnt > 0 else "0"
            ax.text(j, i, lbl, ha="center", va="center", fontsize=8.1,
                    fontweight="bold" if cnt > 0 else "normal", color=tcol)

    cbar = fig.colorbar(im, ax=ax, pad=0.02, fraction=0.03)
    cbar.set_label("Share Within Governorate (%)", fontsize=9.5)
    ax.set_title(
        "Facility Ecosystem Mix Across Top 12 Governorates (★ = UHIS Phase 1; Cell = Count & Row Share %)",
        loc="left", fontsize=12.0, pad=12,
    )
    fig.suptitle(
        "Regional Specialization Matrix: UHIS Governorates Lead in Primary Care vs. Cairo & Alexandria Hospital Hubs",
        fontsize=13.5, fontweight="bold", color=PALETTE["navy"], y=1.00,
    )
    _add_footer(fig, "Req 5 EDA — Highlights structural service gaps (e.g., Aswan 0 Radiology, Alexandria 0 Pharmacies, Minya 0 Labs)")
    saved.append(_save(fig, "10_gov_category_heatmap_and_risk_map.png"))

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
