"""Build a sleek, ultra-simple, offline-capable bilingual (EN/AR) HTML Dashboard for GAHAR.

Designed so ANY stakeholder (non-technical doctor, professor, or analyst) can explore
Egypt's 1,144 GAHAR healthcare facilities in seconds with:
  - Custom inline GAHAR Healthcare Shield SVG logo & clean minimalist UI icons
  - One-click English / Arabic (RTL) interface switch
  - Simple 1-row toolbar: Arabic/English search, Governorate dropdown, Sector & Status quick-pills
  - 4 clean hero KPI cards + live dynamic plain-language insight bar
  - 4 focused tabs: Overview, Interactive Egypt Map, Growth & 2027 Wave, Facility Directory + CSV Export

Run directly:
    python src/build_dashboard.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.offline as po

from prepare_data import PROCESSED_CSV, PROJECT_ROOT, RAW_CSV, prepare_gahar_data

REPORTS_DIR = PROJECT_ROOT / "reports"
DASHBOARD_HTML = REPORTS_DIR / "GAHAR_Interactive_Dashboard.html"
DASHBOARD_DATA_JSON = REPORTS_DIR / "gahar_dashboard_data.json"

# Accurate (lon, lat) centroids for all 27 Egyptian governorates
GOV_COORDS: dict[str, tuple[float, float]] = {
    "Cairo": (31.236, 30.044),
    "Giza": (31.209, 30.013),
    "Alexandria": (29.919, 31.200),
    "Qalyubia": (31.242, 30.329),
    "Port Said": (32.302, 31.265),
    "Suez": (32.550, 29.967),
    "Ismailia": (32.272, 30.597),
    "Damietta": (31.814, 31.418),
    "Dakahlia": (31.380, 31.041),
    "Sharqia": (31.502, 30.588),
    "Kafr El-Sheikh": (30.939, 31.111),
    "Gharbia": (31.000, 30.786),
    "Menoufia": (30.987, 30.550),
    "Beheira": (30.470, 31.036),
    "Faiyum": (30.842, 29.308),
    "Beni Suef": (31.098, 29.066),
    "Minya": (30.750, 28.109),
    "Asyut": (31.184, 27.181),
    "Sohag": (31.695, 26.557),
    "Qena": (32.717, 26.155),
    "Luxor": (32.640, 25.687),
    "Aswan": (32.899, 24.089),
    "Red Sea": (33.812, 26.750),
    "New Valley": (29.000, 25.447),
    "Matrouh": (27.237, 31.354),
    "North Sinai": (33.800, 31.132),
    "South Sinai": (33.830, 28.450),
}

GOV_AR: dict[str, str] = {
    "Cairo": "القاهرة",
    "Giza": "الجيزة",
    "Alexandria": "الإسكندرية",
    "Qalyubia": "القليوبية",
    "Port Said": "بورسعيد",
    "Suez": "السويس",
    "Ismailia": "الإسماعيلية",
    "Damietta": "دمياط",
    "Dakahlia": "الدقهلية",
    "Sharqia": "الشرقية",
    "Kafr El-Sheikh": "كفر الشيخ",
    "Gharbia": "الغربية",
    "Menoufia": "المنوفية",
    "Beheira": "البحيرة",
    "Faiyum": "الفيوم",
    "Beni Suef": "بني سويف",
    "Minya": "المنيا",
    "Asyut": "أسيوط",
    "Sohag": "سوهاج",
    "Qena": "قنا",
    "Luxor": "الأقصر",
    "Aswan": "أسوان",
    "Red Sea": "البحر الأحمر",
    "New Valley": "الوادي الجديد",
    "Matrouh": "مطروح",
    "North Sinai": "شمال سيناء",
    "South Sinai": "جنوب سيناء",
    "Unspecified": "غير محدد",
}

# Clean simplified Egypt coastline & Nile River polylines for offline map
EGYPT_BORDER_LON = [
    25.15, 25.00, 25.00, 25.00, 36.88, 35.60, 34.80, 34.10, 33.85, 32.95, 32.55,
    32.65, 33.40, 34.25, 34.90, 34.50, 34.24, 33.80, 32.90, 32.30, 31.82, 31.10,
    30.30, 29.85, 28.95, 27.24, 25.95, 25.15,
]
EGYPT_BORDER_LAT = [
    31.65, 29.50, 25.00, 22.00, 22.00, 23.90, 25.10, 26.55, 27.30, 28.40, 29.95,
    29.40, 28.15, 27.75, 29.50, 30.30, 31.22, 31.14, 31.05, 31.28, 31.48, 31.58,
    31.32, 31.20, 30.88, 31.36, 31.52, 31.65,
]
NILE_LON = [32.90, 32.64, 32.72, 31.69, 31.18, 30.75, 31.10, 31.24, 31.12, 30.40, 31.24, 31.81]
NILE_LAT = [22.20, 25.69, 26.16, 26.56, 27.18, 28.11, 29.07, 30.04, 30.18, 31.45, 30.18, 31.50]

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GAHAR Egypt — Healthcare Accreditation Explorer</title>
  <style>
    :root {
      --navy: #0F2942;
      --navy-soft: #1E3A5F;
      --teal: #0D9488;
      --teal-dark: #0F766E;
      --teal-soft: #F0FDFA;
      --amber: #D97706;
      --amber-soft: #FFFBEB;
      --red: #DC2626;
      --red-soft: #FEF2F2;
      --gray: #94A3B8;
      --bg: #F4F7FB;
      --surface: #FFFFFF;
      --border: #E2E8F0;
      --text: #0F172A;
      --muted: #64748B;
      --shadow-sm: 0 2px 8px rgba(15, 41, 66, 0.05);
      --shadow-md: 0 8px 24px rgba(15, 41, 66, 0.08);
      --radius: 14px;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, "Helvetica Neue", Tahoma, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }

    /* ---------- Top Navigation Header ---------- */
    .topbar {
      background: linear-gradient(120deg, #0B2136 0%, #113C56 58%, #0E6E6C 100%);
      color: #FFFFFF;
      padding: 14px 24px;
      border-bottom: 3px solid #F59E0B;
      box-shadow: 0 4px 20px rgba(11, 33, 54, 0.18);
    }
    .topbar-inner {
      max-width: 1320px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 13px;
    }
    .logo-badge {
      width: 48px;
      height: 48px;
      flex-shrink: 0;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.12);
      border: 1.5px solid rgba(255, 255, 255, 0.25);
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.16);
    }
    .brand-title {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .brand-title h1 {
      margin: 0;
      font-size: 1.32rem;
      font-weight: 800;
      letter-spacing: -0.015em;
    }
    .egypt-tag {
      background: rgba(245, 158, 11, 0.22);
      border: 1px solid rgba(251, 191, 36, 0.55);
      color: #FDE68A;
      font-size: 0.7rem;
      font-weight: 800;
      padding: 2px 8px;
      border-radius: 999px;
      letter-spacing: 0.04em;
    }
    .brand-sub {
      margin: 2px 0 0;
      font-size: 0.84rem;
      color: #CCFBF1;
      opacity: 0.95;
    }
    .top-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .top-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      border: 1px solid rgba(255,255,255,0.28);
      background: rgba(255,255,255,0.12);
      color: #FFFFFF;
      padding: 8px 13px;
      border-radius: 10px;
      font-size: 0.82rem;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .top-btn:hover { background: rgba(255,255,255,0.22); transform: translateY(-1px); }
    .top-btn.lang-btn {
      background: #FFFFFF;
      color: var(--navy);
      border-color: #FFFFFF;
    }
    .top-btn.reset-hot {
      background: #F59E0B;
      color: #0F172A;
      border-color: #F59E0B;
    }
    .top-btn svg { width: 15px; height: 15px; flex-shrink: 0; }

    /* ---------- Main Shell ---------- */
    .shell {
      max-width: 1320px;
      margin: 0 auto;
      padding: 18px 20px 40px;
    }

    /* ---------- Friendly 1-Row Control Bar ---------- */
    .controls-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 11px 14px;
      box-shadow: var(--shadow-sm);
      margin-bottom: 16px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 9px;
    }
    .search-wrap {
      position: relative;
      flex: 1 1 180px;
      min-width: 170px;
    }
    .search-wrap svg {
      position: absolute;
      top: 50%;
      inset-inline-start: 11px;
      transform: translateY(-50%);
      width: 16px;
      height: 16px;
      color: var(--muted);
      pointer-events: none;
    }
    .search-wrap input {
      width: 100%;
      padding: 9px 12px;
      padding-inline-start: 35px;
      border: 1px solid #CBD5E1;
      border-radius: 10px;
      font-size: 0.87rem;
      background: #F8FAFC;
      color: var(--text);
      transition: border-color 0.15s, background 0.15s;
    }
    .search-wrap input:focus {
      outline: none;
      border-color: var(--teal);
      background: #FFFFFF;
    }
    .gov-select {
      padding: 9px 12px;
      border: 1px solid #CBD5E1;
      border-radius: 10px;
      font-size: 0.86rem;
      font-weight: 600;
      background: #F8FAFC;
      color: var(--navy);
      min-width: 175px;
      cursor: pointer;
    }
    .gov-select:focus { outline: none; border-color: var(--teal); background: #FFFFFF; }

    .pill-group {
      display: inline-flex;
      align-items: center;
      background: #F1F5F9;
      padding: 3px;
      border-radius: 10px;
      gap: 2px;
      flex-wrap: wrap;
    }
    .pill {
      border: none;
      background: transparent;
      color: var(--muted);
      padding: 6px 11px;
      border-radius: 8px;
      font-size: 0.8rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.15s ease;
    }
    .pill:hover { color: var(--navy); }
    .pill.active {
      background: #FFFFFF;
      color: var(--navy);
      box-shadow: 0 1px 4px rgba(15, 41, 66, 0.12);
    }
    .dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
    .dot-full { background: var(--teal-dark); }
    .dot-cond { background: var(--amber); }
    .dot-adv  { background: var(--red); }

    .count-chip {
      margin-inline-start: auto;
      background: var(--teal-soft);
      border: 1px solid #99F6E4;
      color: var(--teal-dark);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 800;
      white-space: nowrap;
    }

    /* ---------- 4 Spacious Hero KPI Cards ---------- */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      margin-bottom: 14px;
    }
    @media (max-width: 960px) { .kpi-grid { grid-template-columns: repeat(2, 1fr); } }
    @media (max-width: 540px) { .kpi-grid { grid-template-columns: 1fr; } }

    .kpi-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 15px 17px;
      box-shadow: var(--shadow-sm);
      display: flex;
      align-items: flex-start;
      gap: 13px;
      transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
    }
    .kpi-card.clickable { cursor: pointer; }
    .kpi-card.clickable:hover {
      transform: translateY(-2px);
      box-shadow: var(--shadow-md);
      border-color: #CBD5E1;
    }
    .kpi-card.alert-on {
      border-color: var(--red);
      background: var(--red-soft);
      box-shadow: 0 0 0 2px rgba(220, 38, 38, 0.15);
    }
    .kpi-icon {
      width: 44px;
      height: 44px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .kpi-icon svg { width: 22px; height: 22px; }
    .ic-navy { background: #E0EBF5; color: var(--navy); }
    .ic-teal { background: #CCFBF1; color: var(--teal-dark); }
    .ic-amber { background: #FEF3C7; color: #B45309; }
    .ic-red { background: #FEE2E2; color: var(--red); }

    .kpi-label { font-size: 0.77rem; font-weight: 700; color: var(--muted); }
    .kpi-num { font-size: 1.68rem; font-weight: 800; color: var(--navy); line-height: 1.15; margin: 2px 0; }
    .kpi-sub { font-size: 0.77rem; color: var(--muted); }

    /* ---------- Dynamic Plain-Language Insight Strip ---------- */
    .story-bar {
      background: linear-gradient(90deg, #F0FDFA 0%, #FFFFFF 100%);
      border: 1px solid #99F6E4;
      border-inline-start: 4px solid var(--teal);
      border-radius: 12px;
      padding: 11px 15px;
      margin-bottom: 16px;
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 0.9rem;
      color: var(--navy);
    }
    .story-bar svg { width: 20px; height: 20px; color: var(--teal); flex-shrink: 0; }
    .active-cat-pill {
      display: none;
      margin-inline-start: auto;
      background: var(--navy);
      color: #FFFFFF;
      font-size: 0.76rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      cursor: pointer;
      border: none;
      white-space: nowrap;
    }

    /* ---------- Segmented Modern Tabs ---------- */
    .tabs {
      display: flex;
      gap: 8px;
      margin-bottom: 16px;
      flex-wrap: wrap;
      background: #E8EEF6;
      padding: 5px;
      border-radius: 13px;
      width: fit-content;
    }
    .tab-btn {
      border: none;
      background: transparent;
      color: var(--navy-soft);
      padding: 9px 18px;
      border-radius: 10px;
      font-size: 0.87rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      transition: all 0.16s ease;
    }
    .tab-btn svg { width: 16px; height: 16px; }
    .tab-btn:hover { color: var(--navy); background: rgba(255,255,255,0.55); }
    .tab-btn.active {
      background: #FFFFFF;
      color: var(--navy);
      box-shadow: 0 2px 10px rgba(15, 41, 66, 0.11);
    }
    .tab-panel { display: none; }
    .tab-panel.active { display: block; }

    /* ---------- Cards & Grids ---------- */
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      margin-bottom: 16px;
    }
    .grid-map {
      display: grid;
      grid-template-columns: minmax(0, 1.65fr) minmax(0, 1fr);
      gap: 16px;
      margin-bottom: 16px;
    }
    @media (max-width: 920px) {
      .grid-2, .grid-map { grid-template-columns: 1fr; }
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px 20px;
      box-shadow: var(--shadow-sm);
    }
    .card-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
      margin-bottom: 10px;
    }
    .card h2 {
      margin: 0;
      font-size: 1.03rem;
      font-weight: 800;
      color: var(--navy);
    }
    .card-sub {
      margin: 2px 0 0;
      font-size: 0.81rem;
      color: var(--muted);
    }
    .hint-badge {
      background: #F1F5F9;
      color: var(--muted);
      font-size: 0.72rem;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 999px;
      white-space: nowrap;
    }
    .chart-box { width: 100%; min-height: 330px; }
    .map-box { width: 100%; min-height: 500px; }

    /* ---------- Map Spotlight Side Panel ---------- */
    .gov-list {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-top: 8px;
    }
    .gov-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 9px 12px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: #FAFCFF;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .gov-row:hover {
      border-color: var(--teal);
      background: var(--teal-soft);
      transform: translateX(2px);
    }
    .gov-row-name { font-weight: 700; color: var(--navy); font-size: 0.88rem; display: flex; align-items: center; gap: 6px; }
    .uhis-pill {
      background: #CCFBF1;
      color: var(--teal-dark);
      font-size: 0.68rem;
      font-weight: 800;
      padding: 1px 6px;
      border-radius: 6px;
    }
    .gov-row-meta { font-size: 0.8rem; color: var(--muted); font-weight: 700; }

    .spot-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
      margin: 14px 0;
    }
    .spot-stat {
      background: #F8FAFC;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
    }
    .spot-stat .l { font-size: 0.74rem; color: var(--muted); font-weight: 700; }
    .spot-stat .v { font-size: 1.25rem; font-weight: 800; color: var(--navy); }
    .primary-btn {
      width: 100%;
      border: none;
      background: var(--navy);
      color: #FFFFFF;
      padding: 10px 14px;
      border-radius: 10px;
      font-size: 0.85rem;
      font-weight: 700;
      cursor: pointer;
      margin-top: 10px;
    }
    .primary-btn:hover { background: var(--teal-dark); }

    /* ---------- Quarter Drill-Down Drawer ---------- */
    .drill-drawer {
      background: #FFFBEB;
      border: 1px solid #FDE68A;
      border-radius: var(--radius);
      padding: 15px 18px;
      margin-top: 14px;
    }
    .drill-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 10px;
    }

    /* ---------- Clean Facility Directory Table ---------- */
    .table-tools {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 12px;
    }
    .sort-select {
      padding: 7px 11px;
      border: 1px solid #CBD5E1;
      border-radius: 9px;
      font-size: 0.82rem;
      font-weight: 600;
      color: var(--navy);
      background: #FFFFFF;
    }
    .table-wrap {
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: 11px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.84rem;
    }
    thead th {
      background: #F8FAFC;
      color: var(--navy);
      font-weight: 800;
      text-align: start;
      padding: 11px 12px;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }
    tbody td {
      padding: 10px 12px;
      border-bottom: 1px solid #F1F5F9;
      vertical-align: middle;
    }
    tbody tr:hover { background: #F8FAFC; }
    tbody tr:last-child td { border-bottom: none; }

    .badge {
      display: inline-block;
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 800;
      white-space: nowrap;
    }
    .b-full { background: #CCFBF1; color: #0F766E; }
    .b-cond { background: #FEF3C7; color: #B45309; }
    .b-adv  { background: #FEE2E2; color: #B91C1C; }
    .b-unsp { background: #E2E8F0; color: #475569; }
    .b-alert { background: #FEF2F2; color: #DC2626; border: 1px solid #FECACA; font-size: 0.68rem; margin-inline-start: 4px; }

    .pager {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 12px;
      font-size: 0.82rem;
      color: var(--muted);
    }
    .pager button {
      border: 1px solid #CBD5E1;
      background: #FFFFFF;
      color: var(--navy);
      padding: 6px 12px;
      border-radius: 8px;
      font-weight: 700;
      cursor: pointer;
    }
    .pager button:disabled { opacity: 0.4; cursor: default; }

    footer {
      text-align: center;
      font-size: 0.79rem;
      color: var(--muted);
      margin-top: 24px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
    }
  </style>
  <script type="text/javascript">__PLOTLY_JS__</script>
</head>
<body>

<!-- ==================== TOP BRAND NAVBAR ==================== -->
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <!-- Custom Offline GAHAR Egypt Healthcare Shield Emblem SVG -->
      <div class="logo-badge" aria-label="GAHAR Analytics Logo">
        <svg viewBox="0 0 48 48" width="36" height="36" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <linearGradient id="shieldGrad" x1="6" y1="4" x2="42" y2="44" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stop-color="#2DD4BF"/>
              <stop offset="100%" stop-color="#0D9488"/>
            </linearGradient>
          </defs>
          <path d="M24 4L40 10.5V22.5C40 32.8 33.1 40.7 24 44C14.9 40.7 8 32.8 8 22.5V10.5L24 4Z"
                fill="url(#shieldGrad)" stroke="#FFFFFF" stroke-width="2"/>
          <rect x="21" y="13" width="6" height="16" rx="1.8" fill="#FFFFFF"/>
          <rect x="16" y="18" width="16" height="6" rx="1.8" fill="#FFFFFF"/>
          <path d="M16 32.5L21.5 37.2L32.5 27.5" stroke="#FDE68A" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
      <div>
        <div class="brand-title">
          <h1 id="tTitle">GAHAR Egypt · Healthcare Accreditation</h1>
          <span class="egypt-tag" id="tBadge">OFFICIAL REGISTRY ANALYTICS</span>
        </div>
        <p class="brand-sub" id="tSub">Simple interactive guide to Egypt's 1,144 accredited healthcare facilities</p>
      </div>
    </div>

    <div class="top-actions">
      <button class="top-btn lang-btn" id="btnLang" onclick="toggleLang()">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
        <span id="lblLang">العربية</span>
      </button>
      <button class="top-btn" onclick="exportCSV()">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
        <span id="lblExport">Export CSV</span>
      </button>
      <button class="top-btn" id="btnReset" onclick="resetAll()">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>
        <span id="lblReset">Reset</span>
      </button>
    </div>
  </div>
</header>

<main class="shell">

  <!-- ==================== SIMPLE 1-ROW FILTER BAR ==================== -->
  <section class="controls-card" aria-label="Filters">
    <div class="search-wrap">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
      <input id="inpSearch" type="text" placeholder="Search facility name (Arabic or English)..." oninput="onSearchInput()" />
    </div>

    <select id="selGov" class="gov-select" onchange="onGovChange()"></select>

    <div class="pill-group" id="sectorPills" role="group" aria-label="Sector Filter">
      <button class="pill active" data-val="ALL" onclick="setSector('ALL')" id="spALL">All Sectors</button>
      <button class="pill" data-val="EHA" onclick="setSector('EHA')" id="spEHA">EHA</button>
      <button class="pill" data-val="MOH" onclick="setSector('MOH')" id="spMOH">MOH</button>
      <button class="pill" data-val="Private" onclick="setSector('Private')" id="spPrivate">Private</button>
      <button class="pill" data-val="Other" onclick="setSector('Other')" id="spOther">Other</button>
    </div>

    <div class="pill-group" id="statusPills" role="group" aria-label="Status Filter">
      <button class="pill active" data-val="ALL" onclick="setStatus('ALL')" id="stALL">All</button>
      <button class="pill" data-val="Full" onclick="setStatus('Full')"><span class="dot dot-full"></span><span id="stFull">Full</span></button>
      <button class="pill" data-val="Conditional" onclick="setStatus('Conditional')"><span class="dot dot-cond"></span><span id="stCond">Conditional</span></button>
      <button class="pill" data-val="Adverse" onclick="setStatus('Adverse')"><span class="dot dot-adv"></span><span id="stAdv">Adverse</span></button>
    </div>

    <span class="count-chip" id="liveCount">1,144 / 1,144</span>
  </section>

  <!-- ==================== 4 HERO KPI CARDS ==================== -->
  <section class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-icon ic-navy">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 21h18"/><path d="M5 21V7l8-4v18"/><path d="M19 21V11l-6-4"/><path d="M9 9h1M9 13h1M9 17h1"/></svg>
      </div>
      <div>
        <div class="kpi-label" id="kLbl1">Total Facilities</div>
        <div class="kpi-num" id="kVal1">1,144</div>
        <div class="kpi-sub" id="kSub1">Across 27 governorates</div>
      </div>
    </div>

    <div class="kpi-card">
      <div class="kpi-icon ic-teal">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>
      </div>
      <div>
        <div class="kpi-label" id="kLbl2">Accredited Rate</div>
        <div class="kpi-num" id="kVal2">87.8%</div>
        <div class="kpi-sub" id="kSub2">632 Full · 372 Conditional</div>
      </div>
    </div>

    <div class="kpi-card clickable" onclick="switchTab('trends')">
      <div class="kpi-icon ic-amber">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
      </div>
      <div>
        <div class="kpi-label" id="kLbl3">2027 Renewals Due</div>
        <div class="kpi-num" id="kVal3">492</div>
        <div class="kpi-sub" id="kSub3">Peak: 166 in Q2 2027</div>
      </div>
    </div>

    <div class="kpi-card clickable" id="cardAlerts" onclick="toggleAlertsOnly()">
      <div class="kpi-icon ic-red">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
      </div>
      <div>
        <div class="kpi-label" id="kLbl4">Registry Alerts</div>
        <div class="kpi-num" id="kVal4">61</div>
        <div class="kpi-sub" id="kSub4">Click to inspect mismatches</div>
      </div>
    </div>
  </section>

  <!-- ==================== DYNAMIC PLAIN-LANGUAGE INSIGHT BAR ==================== -->
  <div class="story-bar">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
    <span id="storyText"></span>
    <button class="active-cat-pill" id="btnClearCat" onclick="setCategory('ALL')"></button>
  </div>

  <!-- ==================== 4 CLEAN NAVIGATION TABS ==================== -->
  <nav class="tabs" role="tablist">
    <button class="tab-btn active" id="tb-overview" onclick="switchTab('overview')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
      <span id="tabLbl1">Overview</span>
    </button>
    <button class="tab-btn" id="tb-map" onclick="switchTab('map')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
      <span id="tabLbl2">Egypt Map</span>
    </button>
    <button class="tab-btn" id="tb-trends" onclick="switchTab('trends')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
      <span id="tabLbl3">Growth &amp; 2027</span>
    </button>
    <button class="tab-btn" id="tb-directory" onclick="switchTab('directory')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
      <span id="tabLbl4">Facilities</span>
    </button>
  </nav>

  <!-- ==================== TAB 1: OVERVIEW ==================== -->
  <section class="tab-panel active" id="panel-overview">
    <div class="grid-2">
      <div class="card">
        <div class="card-head">
          <div>
            <h2 id="c1Title">Accreditation Outcomes</h2>
            <p class="card-sub" id="c1Sub">Share of facilities by accreditation status</p>
          </div>
          <span class="hint-badge" id="hClick1">Click slice to filter</span>
        </div>
        <div id="chartDonut" class="chart-box"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <h2 id="c2Title">Top Healthcare Entities</h2>
            <p class="card-sub" id="c2Sub">EHA leads with 85% Full vs. MOH at 91% Conditional</p>
          </div>
          <span class="hint-badge" id="hTop6">Top 6 entities</span>
        </div>
        <div id="chartEntities" class="chart-box"></div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <div>
          <h2 id="c3Title">Facility Types &amp; Risk Hotspots</h2>
          <p class="card-sub" id="c3Sub">Labs (39%) &amp; Radiology (29%) face the highest adverse rates — click any bar to filter</p>
        </div>
        <span class="hint-badge" id="hClick3">Click bar to filter</span>
      </div>
      <div id="chartCategories" class="chart-box" style="min-height:310px;"></div>
    </div>
  </section>

  <!-- ==================== TAB 2: INTERACTIVE EGYPT MAP ==================== -->
  <section class="tab-panel" id="panel-map">
    <div class="grid-map">
      <div class="card">
        <div class="card-head">
          <div>
            <h2 id="mTitle">Interactive Egypt Facilities Map</h2>
            <p class="card-sub" id="mSub">Bubble size = facility count · Color = Full Accreditation % · Click any governorate</p>
          </div>
          <span class="hint-badge" id="hMap">27 Governorates</span>
        </div>
        <div id="chartMap" class="map-box"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <h2 id="spotTitle">Top Governorates</h2>
            <p class="card-sub" id="spotSub">Click a row or map bubble to zoom in</p>
          </div>
        </div>
        <div id="spotBody"></div>
      </div>
    </div>
  </section>

  <!-- ==================== TAB 3: GROWTH & 2027 RENEWAL WAVE ==================== -->
  <section class="tab-panel" id="panel-trends">
    <div class="grid-2">
      <div class="card">
        <div class="card-head">
          <div>
            <h2 id="gTitle">Annual Growth (2019–2026)</h2>
            <p class="card-sub" id="gSub">11.7× expansion from 31 in 2019 to 362 in 2026</p>
          </div>
          <span class="hint-badge">Public vs Private</span>
        </div>
        <div id="chartGrowth" class="chart-box"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <h2 id="rTitle">Upcoming Renewals by Quarter (2026–2029)</h2>
            <p class="card-sub" id="rSub">492 due in 2027 (peak 166 in Q2) — click any quarter bar to inspect facilities</p>
          </div>
          <span class="hint-badge" id="hClickQ">Click bar to drill down</span>
        </div>
        <div id="chartRenewals" class="chart-box"></div>
      </div>
    </div>

    <div class="drill-drawer" id="quarterDrawer">
      <div class="drill-head">
        <div>
          <strong id="qDrawerTitle" style="color:#92400E;font-size:0.95rem;">2027Q2 Renewal Cohort</strong>
          <span id="qDrawerSub" style="color:#78350F;font-size:0.82rem;margin-inline-start:8px;"></span>
        </div>
        <button class="top-btn" style="background:#0F2942;border:none;padding:6px 12px;" onclick="viewQuarterInDirectory()" id="btnViewQ">Open in Directory →</button>
      </div>
      <div class="table-wrap" style="background:#FFFFFF;">
        <table>
          <thead>
            <tr>
              <th id="qh1">Facility</th>
              <th id="qh2">Governorate</th>
              <th id="qh3">Entity</th>
              <th id="qh4">Type</th>
              <th id="qh5">Status</th>
              <th id="qh6">Renewal Date</th>
            </tr>
          </thead>
          <tbody id="qDrawerBody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- ==================== TAB 4: FACILITY DIRECTORY ==================== -->
  <section class="tab-panel" id="panel-directory">
    <div class="card">
      <div class="table-tools">
        <div>
          <h2 id="dTitle">Facility Directory</h2>
          <p class="card-sub" id="dSub">Browse, sort, and export the exact filtered facilities</p>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <select id="selSort" class="sort-select" onchange="renderDirectory()">
            <option value="name">Sort: Name (A–Z)</option>
            <option value="gov">Sort: Governorate</option>
            <option value="date">Sort: Earliest Renewal</option>
            <option value="status">Sort: Status</option>
          </select>
          <button class="top-btn" style="background:#0D9488;border:none;" onclick="exportCSV()" id="btnDirCsv">Download CSV</button>
        </div>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th id="dh1">Facility Name</th>
              <th id="dh2">Governorate</th>
              <th id="dh3">Entity</th>
              <th id="dh4">Category</th>
              <th id="dh5">Accreditation</th>
              <th id="dh6">Renewal Date</th>
            </tr>
          </thead>
          <tbody id="dirBody"></tbody>
        </table>
      </div>

      <div class="pager">
        <span id="pageInfo">Showing 1–25 of 1,144</span>
        <div style="display:flex;gap:6px;">
          <button id="btnPrev" onclick="changePage(-1)">← Prev</button>
          <button id="btnNext" onclick="changePage(1)">Next →</button>
        </div>
      </div>
    </div>
  </section>

  <footer id="tFooter">
    GAHAR Egypt Healthcare Accreditation Explorer · Data Source: GAHAR Public Registry API (n = 1,144, Dec 2026) · Requirement 5: EDA &amp; Visualization (Kareem Alaa)
  </footer>
</main>

<script>
const DATA = __DATA_JSON__;
const GOV_COORDS = __GOV_COORDS_JSON__;
const GOV_AR = __GOV_AR_JSON__;
const BORDER_LON = __BORDER_LON_JSON__;
const BORDER_LAT = __BORDER_LAT_JSON__;
const NILE_LON = __NILE_LON_JSON__;
const NILE_LAT = __NILE_LAT_JSON__;

const COLORS = {
  Full: "#0F766E",
  Conditional: "#D97706",
  Adverse: "#DC2626",
  Unspecified: "#94A3B8",
  navy: "#0F2942",
  teal: "#0D9488"
};

const CAT_AR = {
  "Primary Care Units": "وحدات الرعاية الأولية",
  "Hospitals": "المستشفيات",
  "Pharmacies": "الصيدليات",
  "Day Surgery / Medical Centers": "مراكز جراحات اليوم الواحد",
  "Laboratories": "المعامل الطبية",
  "Private Clinics": "العيادات الخاصة",
  "Radiology Centers": "مراكز الأشعة",
  "Physical Therapy Centers": "مراكز العلاج الطبيعي",
  "Convalescence / Long-Term Care": "مراكز النقاهة"
};

const ENT_AR = {
  "Egypt Healthcare Authority (EHA)": "هيئة الرعاية الصحية (EHA)",
  "Ministry of Health (MOH)": "وزارة الصحة (MOH)",
  "Private Sector": "القطاع الخاص",
  "University Hospitals": "المستشفيات الجامعية",
  "Specialized Medical Centers (SMC)": "المراكز الطبية المتخصصة",
  "Armed Forces (Military)": "القوات المسلحة",
  "Civil Society / NGOs": "الجمعيات الأهلية",
  "Ministry of Interior (Police)": "وزارة الداخلية",
  "Health Insurance Org. (HIO)": "هيئة التأمين الصحي",
  "Teaching Hospitals (GOTHI)": "المستشفيات التعليمية",
  "Suez Canal Authority": "هيئة قناة السويس"
};

const I18N = {
  en: {
    title: "GAHAR Egypt · Healthcare Accreditation",
    badge: "OFFICIAL REGISTRY ANALYTICS",
    sub: "Simple interactive guide to Egypt's 1,144 accredited healthcare facilities",
    langBtn: "العربية",
    export: "Export CSV",
    reset: "Reset",
    searchPh: "Search facility name (Arabic or English)...",
    allGovs: "All 27 Governorates",
    spALL: "All Sectors", spEHA: "EHA", spMOH: "MOH", spPrivate: "Private", spOther: "Other",
    stALL: "All", stFull: "Full", stCond: "Conditional", stAdv: "Adverse",
    k1: "Total Facilities", k2: "Accredited Rate", k3: "2027 Renewals Due", k4: "Registry Alerts",
    k4Sub: "Click to inspect mismatches", k4SubOn: "Showing alerts only (click to clear)",
    t1: "Overview", t2: "Egypt Map", t3: "Growth & 2027", t4: "Facilities",
    c1Title: "Accreditation Outcomes", c1Sub: "Share of facilities by accreditation status",
    c2Title: "Top Healthcare Entities", c2Sub: "EHA leads with 85% Full vs. MOH at 91% Conditional",
    c3Title: "Facility Types & Risk Hotspots", c3Sub: "Labs (39%) & Radiology (29%) lead adverse rates — click any bar to filter",
    mTitle: "Interactive Egypt Facilities Map", mSub: "Bubble size = count · Color = Full Accreditation % · Click any governorate",
    gTitle: "Annual Growth (2019–2026)", gSub: "11.7× scale-up from 31 in 2019 to 362 in 2026",
    rTitle: "Upcoming Renewals by Quarter (2026–2029)", rSub: "492 due in 2027 (peak 166 in Q2) — click any quarter bar to inspect",
    dTitle: "Facility Directory", dSub: "Browse, sort, and export the exact filtered facilities",
    hClick1: "Click slice to filter", hTop6: "Top 6 entities", hClick3: "Click bar to filter",
    hMap: "27 Governorates", hClickQ: "Click bar to drill down",
    Full: "Full Accreditation", Conditional: "Conditional", Adverse: "Adverse", Unspecified: "Unspecified",
    pub: "Public / State", prv: "Private",
    uhis: "UHIS Phase 1",
    prev: "← Prev", next: "Next →",
    viewDir: "Open in Directory →",
    footer: "GAHAR Egypt Healthcare Accreditation Explorer · Data Source: GAHAR Public Registry API (n = 1,144, Dec 2026) · Requirement 5: EDA & Visualization (Kareem Alaa)"
  },
  ar: {
    title: "هيئة الرعاية والاعتماد (GAHAR) · مصر",
    badge: "لوحة تحليل تفاعلية",
    sub: "دليل تفاعلي مبسّط لاستكشاف 1,144 منشأة صحية معتمدة ومسجلة في مصر",
    langBtn: "English",
    export: "تصدير CSV",
    reset: "إعادة ضبط",
    searchPh: "ابحث باسم المنشأة (بالعربي أو الإنجليزي)...",
    allGovs: "كل المحافظات (27)",
    spALL: "كل القطاعات", spEHA: "الرعاية الصحية", spMOH: "وزارة الصحة", spPrivate: "الخاص", spOther: "أخرى",
    stALL: "الكل", stFull: "كامل", stCond: "مبدئي", stAdv: "مرفوض/منتهي",
    k1: "إجمالي المنشآت", k2: "نسبة الاعتماد", k3: "تجديدات 2027", k4: "تنبيهات السجل",
    k4Sub: "اضغط لعرض التناقضات", k4SubOn: "عرض التنبيهات فقط (اضغط للإلغاء)",
    t1: "نظرة عامة", t2: "خريطة مصر", t3: "النمو و2027", t4: "دليل المنشآت",
    c1Title: "توزيع حالات الاعتماد", c1Sub: "نسبة المنشآت حسب درجة الاعتماد",
    c2Title: "مقارنة أكبر الجهات الصحية", c2Sub: "هيئة الرعاية 85% كامل مقابل وزارة الصحة 91% مبدئي",
    c3Title: "أنواع المنشآت ومناطق الخطورة", c3Sub: "المعامل (39%) والأشعة (29%) الأعلى رفضًا — اضغط على أي نوع للفلترة",
    mTitle: "خريطة مصر التفاعلية للمنشآت", mSub: "حجم الدائرة = عدد المنشآت · اللون = نسبة الاعتماد الكامل · اضغط على أي محافظة",
    gTitle: "النمو السنوي للتسجيل (2019–2026)", gSub: "نمو 11.7 مرة من 31 منشأة في 2019 إلى 362 في 2026",
    rTitle: "موجة التجديدات الربع سنوية (2026–2029)", rSub: "492 تجديدًا في 2027 (ذروة 166 في Q2) — اضغط على أي ربع لعرض منشآته",
    dTitle: "دليل المنشآت الصحية", dSub: "تصفّح ورتّب وصدّر قائمة المنشآت المطابقة للفلاتر",
    hClick1: "اضغط على شريحة للفلترة", hTop6: "أكبر 6 جهات", hClick3: "اضغط للفلترة",
    hMap: "27 محافظة", hClickQ: "اضغط لعرض التفاصيل",
    Full: "اعتماد كامل", Conditional: "اعتماد مبدئي", Adverse: "مرفوض / منتهي", Unspecified: "غير محدد",
    pub: "قطاع عام / حكومي", prv: "قطاع خاص",
    uhis: "تأمين شامل م1",
    prev: "السابق", next: "التالي",
    viewDir: "عرض في الدليل",
    footer: "مستكشف اعتماد المنشآت الصحية (GAHAR مصر) · المصدر: واجهة بيانات GAHAR الرسمية (1,144 منشأة) · المتطلب 5: كريم علاء"
  }
};

const STATE = {
  lang: "en",
  tab: "overview",
  gov: "ALL",
  sector: "ALL",
  status: "ALL",
  category: "ALL",
  search: "",
  alertsOnly: false,
  selectedQuarter: "2027Q2",
  page: 1
};

const PAGE_SIZE = 25;
let FILTERED = DATA.slice();

const ENT_EN_SHORT = {
  "Egypt Healthcare Authority (EHA)": "Healthcare Auth. (EHA)",
  "Ministry of Health (MOH)": "Ministry of Health (MOH)",
  "Private Sector": "Private Sector",
  "University Hospitals": "University Hospitals",
  "Specialized Medical Centers (SMC)": "Specialized Med. (SMC)",
  "Armed Forces (Military)": "Armed Forces",
  "Civil Society / NGOs": "Civil Society / NGOs",
  "Ministry of Interior (Police)": "Interior / Police",
  "Health Insurance Org. (HIO)": "Health Ins. (HIO)",
  "Teaching Hospitals (GOTHI)": "Teaching Hosp.",
  "Suez Canal Authority": "Suez Canal Auth."
};

const CAT_EN_SHORT = {
  "Primary Care Units": "Primary Care Units",
  "Hospitals": "Hospitals",
  "Pharmacies": "Pharmacies",
  "Day Surgery / Medical Centers": "Day Surgery / Med. Ctrs",
  "Laboratories": "Laboratories",
  "Private Clinics": "Private Clinics",
  "Radiology Centers": "Radiology Centers",
  "Physical Therapy Centers": "Physical Therapy",
  "Convalescence / Long-Term Care": "Convalescence / LTC"
};

function T(k) { return I18N[STATE.lang][k] || k; }
function govLabel(g) { return STATE.lang === "ar" ? (GOV_AR[g] || g) : g; }
function catLabel(c) { return STATE.lang === "ar" ? (CAT_AR[c] || c) : (CAT_EN_SHORT[c] || c); }
function entLabel(e) { return STATE.lang === "ar" ? (ENT_AR[e] || e) : (ENT_EN_SHORT[e] || e); }
function statusLabel(s) { return T(s); }

function badgeClass(t) {
  if (t === "Full") return "b-full";
  if (t === "Conditional") return "b-cond";
  if (t === "Adverse") return "b-adv";
  return "b-unsp";
}

function populateGovSelect() {
  const sel = document.getElementById("selGov");
  const cur = STATE.gov;
  const govs = Array.from(new Set(DATA.map(d => d.g).filter(g => g !== "Unspecified"))).sort();
  sel.innerHTML = `<option value="ALL">${T("allGovs")}</option>` +
    govs.map(g => `<option value="${g}">${govLabel(g)}</option>`).join("");
  sel.value = cur;
}

function applyLabels() {
  document.documentElement.lang = STATE.lang;
  document.documentElement.dir = STATE.lang === "ar" ? "rtl" : "ltr";

  const map = {
    tTitle: "title", tBadge: "badge", tSub: "sub", lblLang: "langBtn",
    lblExport: "export", lblReset: "reset",
    spALL: "spALL", spEHA: "spEHA", spMOH: "spMOH", spPrivate: "spPrivate", spOther: "spOther",
    stALL: "stALL", stFull: "stFull", stCond: "stCond", stAdv: "stAdv",
    kLbl1: "k1", kLbl2: "k2", kLbl3: "k3", kLbl4: "k4",
    tabLbl1: "t1", tabLbl2: "t2", tabLbl3: "t3", tabLbl4: "t4",
    c1Title: "c1Title", c1Sub: "c1Sub", c2Title: "c2Title", c2Sub: "c2Sub",
    c3Title: "c3Title", c3Sub: "c3Sub", mTitle: "mTitle", mSub: "mSub",
    gTitle: "gTitle", gSub: "gSub", rTitle: "rTitle", rSub: "rSub",
    dTitle: "dTitle", dSub: "dSub", hClick1: "hClick1", hTop6: "hTop6",
    hClick3: "hClick3", hMap: "hMap", hClickQ: "hClickQ",
    btnPrev: "prev", btnNext: "next", btnViewQ: "viewDir", tFooter: "footer",
    btnDirCsv: "export"
  };
  for (const [id, key] of Object.entries(map)) {
    const el = document.getElementById(id);
    if (el) el.textContent = T(key);
  }
  document.getElementById("inpSearch").placeholder = T("searchPh");

  const headers = STATE.lang === "ar"
    ? ["اسم المنشأة", "المحافظة", "الجهة", "النوع", "الاعتماد", "تاريخ التجديد"]
    : ["Facility Name", "Governorate", "Entity", "Category", "Accreditation", "Renewal Date"];
  ["dh", "qh"].forEach(prefix => {
    headers.forEach((h, idx) => {
      const el = document.getElementById(prefix + (idx + 1));
      if (el) el.textContent = h;
    });
  });

  populateGovSelect();
}

function toggleLang() {
  STATE.lang = STATE.lang === "en" ? "ar" : "en";
  applyLabels();
  updateAll();
}

function setSector(val) {
  STATE.sector = val;
  STATE.page = 1;
  document.querySelectorAll("#sectorPills .pill").forEach(b => b.classList.toggle("active", b.dataset.val === val));
  updateAll();
}

function setStatus(val) {
  STATE.status = val;
  STATE.page = 1;
  document.querySelectorAll("#statusPills .pill").forEach(b => b.classList.toggle("active", b.dataset.val === val));
  updateAll();
}

function setCategory(val) {
  STATE.category = (STATE.category === val) ? "ALL" : val;
  STATE.page = 1;
  updateAll();
}

function onGovChange() {
  STATE.gov = document.getElementById("selGov").value;
  STATE.page = 1;
  updateAll();
}

function onSearchInput() {
  STATE.search = document.getElementById("inpSearch").value.trim().toLowerCase();
  STATE.page = 1;
  updateAll();
}

function toggleAlertsOnly() {
  STATE.alertsOnly = !STATE.alertsOnly;
  STATE.page = 1;
  document.getElementById("cardAlerts").classList.toggle("alert-on", STATE.alertsOnly);
  updateAll();
}

function resetAll() {
  STATE.gov = "ALL";
  STATE.sector = "ALL";
  STATE.status = "ALL";
  STATE.category = "ALL";
  STATE.search = "";
  STATE.alertsOnly = false;
  STATE.selectedQuarter = "2027Q2";
  STATE.page = 1;
  document.getElementById("inpSearch").value = "";
  document.getElementById("selGov").value = "ALL";
  document.getElementById("cardAlerts").classList.remove("alert-on");
  document.querySelectorAll("#sectorPills .pill").forEach(b => b.classList.toggle("active", b.dataset.val === "ALL"));
  document.querySelectorAll("#statusPills .pill").forEach(b => b.classList.toggle("active", b.dataset.val === "ALL"));
  updateAll();
}

function switchTab(tab) {
  STATE.tab = tab;
  ["overview", "map", "trends", "directory"].forEach(t => {
    document.getElementById("tb-" + t).classList.toggle("active", t === tab);
    document.getElementById("panel-" + t).classList.toggle("active", t === tab);
  });
  renderActiveTab();
}

function filterData() {
  FILTERED = DATA.filter(d => {
    if (STATE.gov !== "ALL" && d.g !== STATE.gov) return false;
    if (STATE.sector !== "ALL" && d.s !== STATE.sector) return false;
    if (STATE.status !== "ALL" && d.t !== STATE.status) return false;
    if (STATE.category !== "ALL" && d.c !== STATE.category) return false;
    if (STATE.alertsOnly && !d.mm) return false;
    if (STATE.search) {
      const hay = (d.n + " " + d.g + " " + (GOV_AR[d.g] || "") + " " + d.e + " " + d.c).toLowerCase();
      if (!hay.includes(STATE.search)) return false;
    }
    return true;
  });

  const isFiltered = STATE.gov !== "ALL" || STATE.sector !== "ALL" || STATE.status !== "ALL" ||
                     STATE.category !== "ALL" || STATE.search !== "" || STATE.alertsOnly;
  document.getElementById("btnReset").classList.toggle("reset-hot", isFiltered);

  const catBtn = document.getElementById("btnClearCat");
  if (STATE.category !== "ALL") {
    catBtn.style.display = "inline-block";
    catBtn.textContent = (STATE.lang === "ar" ? "النوع: " : "Type: ") + catLabel(STATE.category) + " ×";
  } else {
    catBtn.style.display = "none";
  }
}

function updateKPIsAndStory() {
  const n = FILTERED.length;
  const full = FILTERED.filter(d => d.t === "Full").length;
  const cond = FILTERED.filter(d => d.t === "Conditional").length;
  const acc = full + cond;
  const accPct = n ? (acc / n * 100).toFixed(1) : "0.0";
  const fullPct = n ? (full / n * 100).toFixed(1) : "0.0";
  const r2027 = FILTERED.filter(d => d.rq && d.rq.startsWith("2027")).length;
  const r2027q2 = FILTERED.filter(d => d.rq === "2027Q2").length;
  const alerts = FILTERED.filter(d => d.mm === 1).length;
  const govs = new Set(FILTERED.map(d => d.g).filter(g => g !== "Unspecified")).size;

  document.getElementById("liveCount").textContent = STATE.lang === "ar"
    ? `${n.toLocaleString()} من ${DATA.length.toLocaleString()} منشأة`
    : `${n.toLocaleString()} / ${DATA.length.toLocaleString()} facilities`;

  document.getElementById("kVal1").textContent = n.toLocaleString();
  document.getElementById("kSub1").textContent = STATE.lang === "ar"
    ? `في ${govs} محافظة` : `Across ${govs} governorate${govs === 1 ? "" : "s"}`;

  document.getElementById("kVal2").textContent = `${accPct}%`;
  document.getElementById("kSub2").textContent = STATE.lang === "ar"
    ? `${full.toLocaleString()} كامل · ${cond.toLocaleString()} مبدئي`
    : `${full.toLocaleString()} Full · ${cond.toLocaleString()} Conditional`;

  document.getElementById("kVal3").textContent = r2027.toLocaleString();
  document.getElementById("kSub3").textContent = STATE.lang === "ar"
    ? `الذروة: ${r2027q2} في الربع الثاني 2027` : `Peak: ${r2027q2} in Q2 2027`;

  document.getElementById("kVal4").textContent = alerts.toLocaleString();
  document.getElementById("kSub4").textContent = STATE.alertsOnly ? T("k4SubOn") : T("k4Sub");

  // Dynamic 1-sentence story bar
  const story = document.getElementById("storyText");
  if (n === 0) {
    story.textContent = STATE.lang === "ar"
      ? "لا توجد منشآت مطابقة للفلاتر الحالية — اضغط «إعادة ضبط» لعرض كل المنشآت."
      : "No facilities match your current filters — click Reset to view all 1,144 facilities.";
    return;
  }
  if (n === DATA.length) {
    story.innerHTML = STATE.lang === "ar"
      ? `تستعرض حاليًا <strong>كل الـ 1,144 منشأة</strong> في مصر: <strong>87.8% معتمدة</strong> — تتصدر هيئة الرعاية الصحية (<strong>85.4% كامل</strong>) مقابل وزارة الصحة (<strong>91.2% مبدئي</strong>)، وتواجه الهيئة ذروة <strong>492 تجديدًا</strong> في 2027.`
      : `Viewing all <strong>1,144 facilities</strong> across Egypt: <strong>87.8% are accredited</strong> — EHA leads at <strong>85.4% Full</strong> vs. MOH at <strong>91.2% Conditional</strong>, with <strong>492 renewals</strong> due in 2027.`;
  } else {
    const topCat = Object.entries(FILTERED.reduce((a, d) => { a[d.c] = (a[d.c] || 0) + 1; return a; }, {}))
      .sort((a, b) => b[1] - a[1])[0];
    const scope = STATE.gov !== "ALL" ? govLabel(STATE.gov) : (STATE.lang === "ar" ? "النطاق المختار" : "Current selection");
    story.innerHTML = STATE.lang === "ar"
      ? `<strong>${scope}</strong>: إجمالي <strong>${n.toLocaleString()}</strong> منشأة — نسبة الاعتماد <strong>${accPct}%</strong> (منها <strong>${fullPct}% كامل</strong>)، وأكثر نوع منتشر هو <strong>${catLabel(topCat[0])}</strong> (${topCat[1]} منشأة).`
      : `<strong>${scope}</strong>: <strong>${n.toLocaleString()}</strong> facilities selected — <strong>${accPct}% accredited</strong> (<strong>${fullPct}% Full</strong>), led by <strong>${topCat[0]}</strong> (${topCat[1]} facilities).`;
  }
}

const PLOT_CFG = { responsive: true, displayModeBar: false };

function renderOverview() {
  // 1. Clean Donut Chart
  const counts = { Full: 0, Conditional: 0, Adverse: 0, Unspecified: 0 };
  FILTERED.forEach(d => { counts[d.t] = (counts[d.t] || 0) + 1; });
  const keys = ["Full", "Conditional", "Adverse", "Unspecified"];
  const accPct = FILTERED.length ? (((counts.Full + counts.Conditional) / FILTERED.length) * 100).toFixed(1) : "0.0";

  Plotly.newPlot("chartDonut", [{
    type: "pie",
    hole: 0.62,
    labels: keys.map(statusLabel),
    values: keys.map(k => counts[k]),
    customdata: keys,
    marker: { colors: keys.map(k => COLORS[k]), line: { color: "#FFFFFF", width: 2.5 } },
    textinfo: "percent",
    textfont: { size: 12, color: "#FFFFFF", family: "Segoe UI, sans-serif" },
    hovertemplate: "<b>%{label}</b><br>%{value:,} (%{percent})<extra></extra>",
    sort: false
  }], {
    margin: { t: 10, b: 48, l: 10, r: 10 },
    height: 330,
    showlegend: true,
    legend: { orientation: "h", x: 0.5, xanchor: "center", y: -0.06, font: { size: 11.5 } },
    annotations: [{
      text: `<b>${accPct}%</b><br><span style="font-size:11px;color:#64748B">${STATE.lang === "ar" ? "معتمد" : "Accredited"}</span>`,
      x: 0.5, y: 0.5, showarrow: false,
      font: { size: 22, color: COLORS.navy }
    }],
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }, PLOT_CFG);

  document.getElementById("chartDonut").on("plotly_click", ev => {
    const clickedKey = ev.points[0].customdata;
    if (clickedKey && clickedKey !== "Unspecified") {
      setStatus(STATE.status === clickedKey ? "ALL" : clickedKey);
    }
  });

  // 2. Top 6 Entities Stacked Horizontal Bar
  const entAgg = {};
  FILTERED.forEach(d => {
    if (!entAgg[d.e]) entAgg[d.e] = { Full: 0, Conditional: 0, Adverse: 0, Unspecified: 0, tot: 0 };
    entAgg[d.e][d.t]++; entAgg[d.e].tot++;
  });
  const topEnts = Object.entries(entAgg)
    .sort((a, b) => b[1].tot - a[1].tot)
    .slice(0, 6)
    .sort((a, b) => (a[1].Full / a[1].tot) - (b[1].Full / b[1].tot));

  const entY = topEnts.map(([k, v]) => `${entLabel(k)} (${v.tot})`);
  const entTraces = keys.map(k => ({
    type: "bar",
    orientation: "h",
    name: statusLabel(k),
    y: entY,
    x: topEnts.map(([, v]) => +(v[k] / v.tot * 100).toFixed(1)),
    text: topEnts.map(([, v]) => (v[k] / v.tot * 100) >= 12 ? `${Math.round(v[k] / v.tot * 100)}%` : ""),
    textposition: "inside",
    insidetextanchor: "middle",
    textfont: { color: "#FFFFFF", size: 11 },
    marker: { color: COLORS[k] },
    hovertemplate: `<b>%{y}</b><br>${statusLabel(k)}: %{x:.1f}%<extra></extra>`
  }));

  Plotly.newPlot("chartEntities", entTraces, {
    barmode: "stack",
    height: 330,
    margin: { t: 10, b: 36, l: 10, r: 16 },
    xaxis: { range: [0, 100], ticksuffix: "%", gridcolor: "#E2E8F0" },
    yaxis: { tickfont: { size: 11.5 }, automargin: true },
    showlegend: false,
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }, PLOT_CFG);

  // 3. Top 7 Facility Categories Stacked Bar
  const catAgg = {};
  FILTERED.forEach(d => {
    if (!catAgg[d.c]) catAgg[d.c] = { Full: 0, Conditional: 0, Adverse: 0, Unspecified: 0, tot: 0 };
    catAgg[d.c][d.t]++; catAgg[d.c].tot++;
  });
  const topCats = Object.entries(catAgg)
    .sort((a, b) => b[1].tot - a[1].tot)
    .slice(0, 7)
    .reverse();

  const catY = topCats.map(([k, v]) => `${catLabel(k)} (${v.tot})`);
  const catRaw = topCats.map(([k]) => k);
  const catTraces = keys.map(k => ({
    type: "bar",
    orientation: "h",
    name: statusLabel(k),
    y: catY,
    customdata: catRaw,
    x: topCats.map(([, v]) => +(v[k] / v.tot * 100).toFixed(1)),
    text: topCats.map(([, v]) => (v[k] / v.tot * 100) >= 10 ? `${Math.round(v[k] / v.tot * 100)}%` : ""),
    textposition: "inside",
    insidetextanchor: "middle",
    textfont: { color: "#FFFFFF", size: 11 },
    marker: { color: COLORS[k] },
    hovertemplate: `<b>%{y}</b><br>${statusLabel(k)}: %{x:.1f}%<extra></extra>`
  }));

  Plotly.newPlot("chartCategories", catTraces, {
    barmode: "stack",
    height: 310,
    margin: { t: 12, b: 42, l: 10, r: 20 },
    xaxis: { range: [0, 100], ticksuffix: "%", gridcolor: "#E2E8F0" },
    yaxis: { tickfont: { size: 11.5 }, automargin: true },
    legend: { orientation: "h", x: 0.5, xanchor: "center", y: -0.18, font: { size: 11 } },
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }, PLOT_CFG);

  document.getElementById("chartCategories").on("plotly_click", ev => {
    const rawCat = ev.points[0].customdata;
    if (rawCat) setCategory(rawCat);
  });
}

function renderMap() {
  const agg = {};
  FILTERED.forEach(d => {
    if (!GOV_COORDS[d.g]) return;
    if (!agg[d.g]) agg[d.g] = { tot: 0, full: 0, cond: 0, adv: 0, uhis: d.u };
    agg[d.g].tot++;
    if (d.t === "Full") agg[d.g].full++;
    if (d.t === "Conditional") agg[d.g].cond++;
    if (d.t === "Adverse") agg[d.g].adv++;
  });

  const govs = Object.keys(agg);
  const lons = govs.map(g => GOV_COORDS[g][0]);
  const lats = govs.map(g => GOV_COORDS[g][1]);
  const tots = govs.map(g => agg[g].tot);
  const fullPcts = govs.map(g => +(agg[g].full / agg[g].tot * 100).toFixed(1));
  const sizes = tots.map(v => Math.max(12, Math.min(44, 10 + Math.sqrt(v) * 2.7)));

  const MAP_LABEL_GOVS = new Set(["Alexandria", "Port Said", "Ismailia", "Cairo", "Minya", "South Sinai", "Luxor", "Aswan"]);
  const traces = [
    {
      type: "scatter", mode: "lines", fill: "toself",
      x: BORDER_LON, y: BORDER_LAT,
      fillcolor: "#F7F5EE", line: { color: "#CBD5E1", width: 1.5 },
      hoverinfo: "skip", showlegend: false
    },
    {
      type: "scatter", mode: "lines",
      x: NILE_LON, y: NILE_LAT,
      line: { color: "#60A5FA", width: 2.2 },
      hoverinfo: "skip", showlegend: false
    },
    {
      type: "scatter", mode: "markers+text",
      x: lons, y: lats,
      customdata: govs,
      text: govs.map(g => (MAP_LABEL_GOVS.has(g) || govs.length <= 5) ? govLabel(g) : ""),
      textposition: govs.map(g => g === "Cairo" ? "middle left" : (g === "Port Said" ? "top center" : (g === "Ismailia" ? "middle right" : "top center"))),
      textfont: { size: 10.5, color: "#0F2942" },
      marker: {
        size: sizes,
        color: fullPcts,
        colorscale: [[0, "#DC2626"], [0.45, "#F59E0B"], [1, "#0F766E"]],
        cmin: 0, cmax: 100,
        opacity: 0.9,
        line: { color: "#FFFFFF", width: 2 },
        colorbar: { title: { text: STATE.lang === "ar" ? "% كامل" : "Full %", font: { size: 11 } }, thickness: 12, len: 0.65 }
      },
      hovertemplate: govs.map((g, i) =>
        `<b>${govLabel(g)}</b>${agg[g].uhis ? " ★ " + T("uhis") : ""}<br>` +
        `${STATE.lang === "ar" ? "المنشآت" : "Facilities"}: <b>${tots[i]}</b><br>` +
        `${T("Full")}: <b>${fullPcts[i]}%</b><extra></extra>`
      ),
      showlegend: false
    }
  ];

  Plotly.newPlot("chartMap", traces, {
    height: 500,
    margin: { t: 8, b: 8, l: 8, r: 8 },
    xaxis: { range: [24.5, 37.3], visible: false },
    yaxis: { range: [21.5, 32.1], visible: false, scaleanchor: "x", scaleratio: 1.1 },
    plot_bgcolor: "#EAF4FB",
    paper_bgcolor: "rgba(0,0,0,0)"
  }, PLOT_CFG);

  document.getElementById("chartMap").on("plotly_click", ev => {
    const clickedGov = ev.points[0].customdata;
    if (clickedGov) {
      STATE.gov = (STATE.gov === clickedGov) ? "ALL" : clickedGov;
      document.getElementById("selGov").value = STATE.gov;
      STATE.page = 1;
      updateAll();
    }
  });

  // Side Spotlight Card
  const spotBody = document.getElementById("spotBody");
  if (STATE.gov !== "ALL" && agg[STATE.gov]) {
    const g = STATE.gov;
    const s = agg[g];
    const fp = (s.full / s.tot * 100).toFixed(1);
    const cp = (s.cond / s.tot * 100).toFixed(1);
    document.getElementById("spotTitle").textContent = govLabel(g);
    document.getElementById("spotSub").textContent = s.uhis
      ? (STATE.lang === "ar" ? "★ محافظة مرحلة أولى للتأمين الشامل" : "★ UHIS Phase 1 Governorate")
      : (STATE.lang === "ar" ? "محافظة خارج المرحلة الأولى" : "Non-UHIS Phase 1 Governorate");

    const topCats = Object.entries(FILTERED.reduce((a, d) => { a[d.c] = (a[d.c] || 0) + 1; return a; }, {}))
      .sort((a, b) => b[1] - a[1]).slice(0, 4);

    spotBody.innerHTML = `
      <div class="spot-grid">
        <div class="spot-stat"><div class="l">${T("k1")}</div><div class="v">${s.tot}</div></div>
        <div class="spot-stat"><div class="l">${T("Full")}</div><div class="v" style="color:#0F766E">${fp}%</div></div>
        <div class="spot-stat"><div class="l">${T("Conditional")}</div><div class="v" style="color:#D97706">${cp}%</div></div>
        <div class="spot-stat"><div class="l">${T("Adverse")}</div><div class="v" style="color:#DC2626">${s.adv}</div></div>
      </div>
      <div style="font-size:0.82rem;font-weight:700;color:#475569;margin-bottom:6px;">
        ${STATE.lang === "ar" ? "أكثر أنواع المنشآت:" : "Top facility types:"}
      </div>
      <div class="gov-list">
        ${topCats.map(([c, cnt]) => `<div class="gov-row" style="cursor:default;"><span class="gov-row-name">${catLabel(c)}</span><span class="gov-row-meta">${cnt}</span></div>`).join("")}
      </div>
      <button class="primary-btn" onclick="switchTab('directory')">${T("viewDir")}</button>
      <button class="primary-btn" style="background:#F1F5F9;color:#0F2942;margin-top:6px;" onclick="STATE.gov='ALL';document.getElementById('selGov').value='ALL';updateAll();">
        ${STATE.lang === "ar" ? "← العودة لكل المحافظات" : "← Back to All Governorates"}
      </button>
    `;
  } else {
    document.getElementById("spotTitle").textContent = STATE.lang === "ar" ? "أكبر 10 محافظات" : "Top 10 Governorates";
    document.getElementById("spotSub").textContent = STATE.lang === "ar" ? "اضغط على أي محافظة لعرض تفاصيلها" : "Click any row or map bubble to zoom in";
    const ranked = Object.entries(agg).sort((a, b) => b[1].tot - a[1].tot).slice(0, 10);
    spotBody.innerHTML = `<div class="gov-list">` + ranked.map(([g, s]) => {
      const fp = Math.round(s.full / s.tot * 100);
      return `<div class="gov-row" onclick="STATE.gov='${g}';document.getElementById('selGov').value='${g}';updateAll();">
        <span class="gov-row-name">${govLabel(g)} ${s.uhis ? `<span class="uhis-pill">${T("uhis")}</span>` : ""}</span>
        <span class="gov-row-meta">${s.tot} · <span style="color:#0F766E">${fp}%</span></span>
      </div>`;
    }).join("") + `</div>`;
  }
}

function renderTrends() {
  // 1. Annual Growth (2019–2026)
  const years = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026];
  const pub = years.map(y => FILTERED.filter(d => d.ry === y && d.s !== "Private").length);
  const prv = years.map(y => FILTERED.filter(d => d.ry === y && d.s === "Private").length);

  Plotly.newPlot("chartGrowth", [
    { type: "bar", name: T("pub"), x: years, y: pub, marker: { color: COLORS.navy } },
    { type: "bar", name: T("prv"), x: years, y: prv, marker: { color: COLORS.Conditional } }
  ], {
    barmode: "stack",
    height: 330,
    margin: { t: 16, b: 44, l: 42, r: 12 },
    xaxis: { dtick: 1, type: "category" },
    yaxis: { gridcolor: "#E2E8F0" },
    legend: { orientation: "h", x: 0.5, xanchor: "center", y: -0.18 },
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }, PLOT_CFG);

  // 2. Quarterly Renewal Wave (2026Q1–2029Q4)
  const quarters = [];
  for (let y = 2026; y <= 2029; y++) for (let q = 1; q <= 4; q++) quarters.push(`${y}Q${q}`);
  const qCond = quarters.map(q => FILTERED.filter(d => d.rq === q && d.t === "Conditional").length);
  const qFull = quarters.map(q => FILTERED.filter(d => d.rq === q && d.t === "Full").length);

  Plotly.newPlot("chartRenewals", [
    { type: "bar", name: T("Conditional"), x: quarters, y: qCond, marker: { color: COLORS.Conditional } },
    { type: "bar", name: T("Full"), x: quarters, y: qFull, marker: { color: COLORS.Full } }
  ], {
    barmode: "stack",
    height: 330,
    margin: { t: 16, b: 58, l: 42, r: 12 },
    xaxis: { tickangle: -40, tickfont: { size: 10.5 } },
    yaxis: { gridcolor: "#E2E8F0" },
    legend: { orientation: "h", x: 0.5, xanchor: "center", y: -0.28 },
    shapes: [{
      type: "rect", xref: "x", yref: "paper",
      x0: "2027Q1", x1: "2027Q4", y0: 0, y1: 1,
      fillcolor: "rgba(220,38,38,0.07)", line: { width: 0 }
    }],
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  }, PLOT_CFG);

  document.getElementById("chartRenewals").on("plotly_click", ev => {
    STATE.selectedQuarter = ev.points[0].x;
    renderQuarterDrawer();
  });

  renderQuarterDrawer();
}

function renderQuarterDrawer() {
  const q = STATE.selectedQuarter;
  const rows = FILTERED.filter(d => d.rq === q && (d.t === "Full" || d.t === "Conditional"));
  document.getElementById("qDrawerTitle").textContent = STATE.lang === "ar"
    ? `منشآت تجديد ربع ${q} (${rows.length} منشأة)`
    : `${q} Renewal Cohort (${rows.length} facilities)`;
  document.getElementById("qDrawerSub").textContent = STATE.lang === "ar"
    ? "اضغط على أي عمود ربع سنوي في الرسم لتغييره"
    : "Click any quarter bar above to switch cohort";

  const tbody = document.getElementById("qDrawerBody");
  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:#64748B;padding:18px;">${STATE.lang === "ar" ? "لا توجد تجديدات في هذا الربع ضمن الفلاتر الحالية." : "No accredited renewals in this quarter for the current selection."}</td></tr>`;
    return;
  }
  tbody.innerHTML = rows.slice(0, 12).map(d => `
    <tr>
      <td><strong>${d.n}</strong></td>
      <td>${govLabel(d.g)}</td>
      <td>${entLabel(d.e)}</td>
      <td>${catLabel(d.c)}</td>
      <td><span class="badge ${badgeClass(d.t)}">${statusLabel(d.t)}</span></td>
      <td>${d.rd || "—"}</td>
    </tr>
  `).join("");
}

function viewQuarterInDirectory() {
  switchTab("directory");
  document.getElementById("selSort").value = "date";
  renderDirectory();
}

function renderDirectory() {
  const sortBy = document.getElementById("selSort").value;
  const sorted = FILTERED.slice().sort((a, b) => {
    if (sortBy === "gov") return a.g.localeCompare(b.g);
    if (sortBy === "date") return (a.rd || "9999").localeCompare(b.rd || "9999");
    if (sortBy === "status") return a.t.localeCompare(b.t);
    return a.n.localeCompare(b.n);
  });

  const totalPages = Math.max(1, Math.ceil(sorted.length / PAGE_SIZE));
  if (STATE.page > totalPages) STATE.page = totalPages;
  const start = (STATE.page - 1) * PAGE_SIZE;
  const slice = sorted.slice(start, start + PAGE_SIZE);

  const tbody = document.getElementById("dirBody");
  if (!slice.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:#64748B;padding:24px;">${STATE.lang === "ar" ? "لا توجد نتائج مطابقة." : "No matching facilities found."}</td></tr>`;
  } else {
    tbody.innerHTML = slice.map(d => `
      <tr>
        <td><strong>${d.n}</strong>${d.mm ? `<span class="badge b-alert">${STATE.lang === "ar" ? "تنبيه سجل" : "Alert"}</span>` : ""}</td>
        <td>${govLabel(d.g)}${d.u ? ` <span class="uhis-pill">★</span>` : ""}</td>
        <td>${entLabel(d.e)}</td>
        <td>${catLabel(d.c)}</td>
        <td><span class="badge ${badgeClass(d.t)}">${statusLabel(d.t)}</span></td>
        <td>${d.rd || "—"}</td>
      </tr>
    `).join("");
  }

  const end = Math.min(start + PAGE_SIZE, sorted.length);
  document.getElementById("pageInfo").textContent = sorted.length
    ? (STATE.lang === "ar"
        ? `عرض ${start + 1}–${end} من ${sorted.length.toLocaleString()} (صفحة ${STATE.page} من ${totalPages})`
        : `Showing ${start + 1}–${end} of ${sorted.length.toLocaleString()} (Page ${STATE.page} of ${totalPages})`)
    : "0";
  document.getElementById("btnPrev").disabled = STATE.page <= 1;
  document.getElementById("btnNext").disabled = STATE.page >= totalPages;
}

function changePage(delta) {
  STATE.page += delta;
  renderDirectory();
}

function exportCSV() {
  const headers = ["ID", "Facility_Name", "Governorate", "UHIS_Phase1", "Entity", "Category", "Accreditation_Status", "Renewal_Date", "Registry_Alert"];
  const lines = [headers.join(",")];
  FILTERED.forEach(d => {
    const row = [d.i, d.n, d.g, d.u ? "Yes" : "No", d.e, d.c, d.td, d.rd || "", d.mm ? "Yes" : "No"]
      .map(v => `"${String(v).replace(/"/g, '""')}"`);
    lines.push(row.join(","));
  });
  const blob = new Blob(["\uFEFF" + lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `GAHAR_Filtered_${FILTERED.length}_Facilities.csv`;
  a.click();
}

function renderActiveTab() {
  if (STATE.tab === "overview") renderOverview();
  else if (STATE.tab === "map") renderMap();
  else if (STATE.tab === "trends") renderTrends();
  else if (STATE.tab === "directory") renderDirectory();
}

function updateAll() {
  filterData();
  updateKPIsAndStory();
  renderActiveTab();
}

window.addEventListener("DOMContentLoaded", () => {
  applyLabels();
  updateAll();
});
</script>
</body>
</html>
"""


def _simple_tier(tier: str) -> str:
    if tier == "Full Accreditation":
        return "Full"
    if tier == "Conditional Accreditation":
        return "Conditional"
    if tier in ("Refused / Suspended", "Expired / Cancelled"):
        return "Adverse"
    return "Unspecified"


def _simple_sector(entity_en: str) -> str:
    if entity_en == "Egypt Healthcare Authority (EHA)":
        return "EHA"
    if entity_en == "Ministry of Health (MOH)":
        return "MOH"
    if entity_en == "Private Sector":
        return "Private"
    return "Other"


def build_dashboard(df: pd.DataFrame) -> Path:
    """Compile the sleek, bilingual, offline HTML dashboard and write it to reports/."""
    records = []
    for r in df.itertuples(index=False):
        ry = None if pd.isna(r.registration_year) else int(r.registration_year)
        rq = "" if pd.isna(r.reaccreditation_quarter) else str(r.reaccreditation_quarter)
        rd = "" if pd.isna(r.reAccreditationDate) else str(r.reAccreditationDate)[:10]
        records.append({
            "i": int(r.id),
            "n": "" if pd.isna(r.nameAr) else str(r.nameAr),
            "g": str(r.governorate_label),
            "u": 1 if bool(r.is_uhis_phase1) else 0,
            "s": _simple_sector(str(r.entity_en)),
            "e": str(r.entity_en),
            "c": str(r.category_label),
            "t": _simple_tier(str(r.accreditation_tier)),
            "td": str(r.accreditation_tier),
            "ry": ry,
            "rq": rq,
            "rd": rd,
            "mm": 1 if bool(r.status_active_mismatch) else 0,
        })

    plotly_js = po.get_plotlyjs()
    html = (
        HTML_TEMPLATE
        .replace("__PLOTLY_JS__", plotly_js)
        .replace("__DATA_JSON__", json.dumps(records, ensure_ascii=False))
        .replace("__GOV_COORDS_JSON__", json.dumps(GOV_COORDS, ensure_ascii=False))
        .replace("__GOV_AR_JSON__", json.dumps(GOV_AR, ensure_ascii=False))
        .replace("__BORDER_LON_JSON__", json.dumps(EGYPT_BORDER_LON))
        .replace("__BORDER_LAT_JSON__", json.dumps(EGYPT_BORDER_LAT))
        .replace("__NILE_LON_JSON__", json.dumps(NILE_LON))
        .replace("__NILE_LAT_JSON__", json.dumps(NILE_LAT))
    )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    DASHBOARD_HTML.write_text(html, encoding="utf-8")
    DASHBOARD_DATA_JSON.write_text(
        json.dumps(
            {
                "records": records,
                "gov_coords": GOV_COORDS,
                "gov_ar": GOV_AR,
                "border_lon": EGYPT_BORDER_LON,
                "border_lat": EGYPT_BORDER_LAT,
                "nile_lon": NILE_LON,
                "nile_lat": NILE_LAT,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    return DASHBOARD_HTML


def main() -> None:
    if PROCESSED_CSV.exists():
        df = pd.read_csv(PROCESSED_CSV)
    else:
        df = prepare_gahar_data(RAW_CSV, PROCESSED_CSV)
    out = build_dashboard(df)
    print(f"Built sleek bilingual offline dashboard ({out.stat().st_size / (1024 * 1024):.2f} MB) -> {out}")


if __name__ == "__main__":
    main()
