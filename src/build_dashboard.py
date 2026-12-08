"""Build a standalone, offline-capable interactive HTML Executive Dashboard for GAHAR.

Embeds Plotly.js offline + all 1,144 cleaned GAHAR facilities so stakeholders can
filter across Region, Governorate, Entity, Category, and Tier in real time, click
governorates on an interactive Egypt map, drill down into quarterly 2027 renewal
cohorts, search facilities in Arabic/English, and export filtered CSV slices.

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

# Clean simplified Egypt mainland + Sinai coastline + Nile River polylines for offline map
EGYPT_BORDER_LON = [
    25.15, 25.00, 25.00, 25.00, 36.88, 35.60, 34.80, 34.10, 33.85, 32.95, 32.55,
    32.65, 33.40, 34.25, 34.90, 34.50, 34.24, 33.80, 32.90, 32.30, 31.82, 31.10,
    30.30, 29.85, 28.95, 27.24, 25.95, 25.15
]
EGYPT_BORDER_LAT = [
    31.65, 29.50, 25.00, 22.00, 22.00, 23.90, 25.10, 26.55, 27.30, 28.40, 29.95,
    29.40, 28.15, 27.75, 29.50, 30.30, 31.22, 31.14, 31.05, 31.28, 31.48, 31.58,
    31.32, 31.20, 30.88, 31.36, 31.52, 31.65
]
NILE_LON = [32.90, 32.64, 32.72, 31.69, 31.18, 30.75, 31.10, 31.24, 31.12, 30.40, 31.24, 31.81]
NILE_LAT = [22.20, 25.69, 26.16, 26.56, 27.18, 28.11, 29.07, 30.04, 30.18, 31.45, 30.18, 31.50]

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GAHAR Healthcare Facilities Accreditation — Interactive Analytics Dashboard</title>
  <style>
    :root {
      --navy: #0F2942;
      --slate-blue: #2B5B84;
      --teal: #0D9488;
      --full: #0F766E;
      --cond: #D97706;
      --exp: #6366F1;
      --ref: #DC2626;
      --unspec: #94A3B8;
      --bg: #F1F5F9;
      --card: #FFFFFF;
      --border: #E2E8F0;
      --text: #0F172A;
      --muted: #64748B;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }
    header {
      background: linear-gradient(125deg, #0F2942 0%, #164E63 65%, #0D9488 100%);
      color: #FFFFFF;
      padding: 20px 26px 18px;
      border-bottom: 4px solid #F59E0B;
      box-shadow: 0 4px 16px rgba(15, 41, 66, 0.16);
    }
    .header-inner {
      max-width: 1460px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
    }
    .brand h1 {
      margin: 0;
      font-size: 1.48rem;
      font-weight: 800;
      letter-spacing: -0.015em;
    }
    .brand p {
      margin: 4px 0 0;
      font-size: 0.86rem;
      color: #CFFAFE;
    }
    .header-actions {
      display: flex;
      align-items: center;
      gap: 9px;
      flex-wrap: wrap;
    }
    .pill-hero {
      background: rgba(255,255,255,0.16);
      border: 1px solid rgba(255,255,255,0.3);
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 0.77rem;
      font-weight: 600;
    }
    .btn {
      border: none;
      padding: 7px 14px;
      border-radius: 7px;
      font-weight: 700;
      font-size: 0.81rem;
      cursor: pointer;
      transition: transform 0.1s ease, filter 0.15s ease;
    }
    .btn:hover { filter: brightness(1.06); transform: translateY(-1px); }
    .btn-amber { background: #F59E0B; color: #0F172A; }
    .btn-light { background: #FFFFFF; color: var(--navy); }

    .container {
      max-width: 1460px;
      margin: 0 auto;
      padding: 16px 22px 42px;
    }

    /* Quick Presets Bar */
    .preset-strip {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 7px;
      margin-bottom: 12px;
    }
    .preset-label {
      font-size: 0.76rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      margin-right: 4px;
    }
    .chip {
      background: #FFFFFF;
      border: 1px solid #CBD5E1;
      color: var(--navy);
      padding: 5px 11px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .chip:hover { border-color: var(--teal); color: var(--teal); }
    .chip.active {
      background: var(--navy);
      color: #FFFFFF;
      border-color: var(--navy);
    }

    /* Sticky Filter Bar */
    .filter-bar {
      position: sticky;
      top: 0;
      z-index: 40;
      background: rgba(255,255,255,0.97);
      backdrop-filter: blur(8px);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 12px 15px;
      margin-bottom: 14px;
      box-shadow: 0 6px 18px rgba(15, 41, 66, 0.07);
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
      gap: 11px;
    }
    .filter-group label {
      display: block;
      font-size: 0.71rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.045em;
      color: var(--muted);
      margin-bottom: 4px;
    }
    .filter-group select {
      width: 100%;
      padding: 7px 10px;
      border: 1px solid #CBD5E1;
      border-radius: 7px;
      font-size: 0.85rem;
      background: #FFFFFF;
      color: var(--text);
      font-weight: 500;
    }

    /* KPI Strip */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-top: 4px solid var(--navy);
      border-radius: 10px;
      padding: 13px 15px;
      box-shadow: 0 2px 8px rgba(15, 41, 66, 0.04);
    }
    .kpi-card.k-full { border-top-color: var(--full); }
    .kpi-card.k-cond { border-top-color: var(--cond); }
    .kpi-card.k-ref  { border-top-color: var(--ref); }
    .kpi-card.k-exp  { border-top-color: var(--exp); }
    .kpi-card.k-teal { border-top-color: var(--teal); }
    .kpi-label {
      font-size: 0.72rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
    }
    .kpi-val {
      font-size: 1.56rem;
      font-weight: 800;
      color: var(--navy);
      margin: 4px 0 2px;
    }
    .kpi-sub {
      font-size: 0.78rem;
      color: var(--muted);
    }

    /* Tabs */
    .tabs {
      display: flex;
      gap: 7px;
      flex-wrap: wrap;
      margin-bottom: 14px;
      border-bottom: 2px solid #CBD5E1;
      padding-bottom: 9px;
    }
    .tab-btn {
      background: #FFFFFF;
      border: 1px solid #CBD5E1;
      color: var(--text);
      padding: 9px 15px;
      border-radius: 8px;
      font-size: 0.85rem;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .tab-btn:hover { border-color: var(--teal); }
    .tab-btn.active {
      background: var(--navy);
      color: #FFFFFF;
      border-color: var(--navy);
    }
    .tab-panel { display: none; }
    .tab-panel.active { display: block; }

    /* Cards & Layout */
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
      gap: 15px;
      margin-bottom: 15px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 15px 18px;
      margin-bottom: 15px;
      box-shadow: 0 2px 10px rgba(15, 41, 66, 0.04);
    }
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 8px;
    }
    .card-title {
      font-size: 1.02rem;
      font-weight: 800;
      color: var(--navy);
      margin: 0;
    }
    .card-sub {
      font-size: 0.80rem;
      color: var(--muted);
      margin: 2px 0 0;
    }
    .takeaway {
      background: #F8FAFC;
      border-left: 3.5px solid var(--teal);
      padding: 8px 12px;
      border-radius: 4px;
      font-size: 0.82rem;
      margin-top: 8px;
    }
    .plot-box { width: 100%; height: 375px; }
    .plot-tall { width: 100%; height: 440px; }

    .drill-banner {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      background: #ECFEFF;
      border: 1px solid #A5F3FC;
      padding: 9px 14px;
      border-radius: 8px;
      margin-bottom: 12px;
      font-size: 0.84rem;
    }

    /* Search & Tables */
    .dir-controls {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 12px;
    }
    .search-input {
      flex: 1 1 280px;
      padding: 8px 12px;
      border: 1px solid #CBD5E1;
      border-radius: 7px;
      font-size: 0.88rem;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.82rem;
    }
    th, td {
      padding: 8px 10px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }
    th {
      background: var(--navy);
      color: #FFFFFF;
      font-size: 0.75rem;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      position: sticky;
      top: 0;
    }
    tr:nth-child(even) td { background: #F8FAFC; }
    .ar-cell { direction: rtl; text-align: right; font-weight: 600; }
    .badge {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.72rem;
      font-weight: 700;
      white-space: nowrap;
    }
    .b-full { background: #CCFBF1; color: #115E59; }
    .b-cond { background: #FEF3C7; color: #92400E; }
    .b-exp  { background: #E0E7FF; color: #3730A3; }
    .b-ref  { background: #FEE2E2; color: #991B1B; }
    .b-uns  { background: #E2E8F0; color: #334155; }
    .b-warn { background: #FEF2F2; color: #B91C1C; border: 1px solid #FECACA; margin-left: 4px; }

    .pagination {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 10px;
      font-size: 0.82rem;
      color: var(--muted);
    }
    footer {
      text-align: center;
      color: var(--muted);
      font-size: 0.79rem;
      margin-top: 22px;
      padding-top: 14px;
      border-top: 1px solid #CBD5E1;
    }
  </style>
</head>
<body>
<header>
  <div class="header-inner">
    <div class="brand">
      <h1>GAHAR Healthcare Facilities Accreditation — Interactive Analytics Dashboard</h1>
      <p>Egypt Public Registry Intelligence &middot; 1,144 Facilities &middot; 27 Governorates &middot; 2019–2029 Cycles &middot; Real-Time Cross-Filtering &amp; Drill-Down</p>
    </div>
    <div class="header-actions">
      <span class="pill-hero" id="activeScopePill">Showing: All 1,144 Facilities (100%)</span>
      <span class="pill-hero">Req 5 EDA &amp; Viz &middot; Kareem Alaa</span>
      <button class="btn btn-light" onclick="exportFilteredCSV()">Export Filtered CSV</button>
      <button class="btn btn-amber" onclick="resetAll()">Reset All</button>
    </div>
  </div>
</header>

<div class="container">
  <!-- Quick Preset Story Chips -->
  <div class="preset-strip">
    <span class="preset-label">Quick Story Views:</span>
    <button class="chip active" id="pre-all" onclick="applyPreset('all', this)">All Egypt (1,144)</button>
    <button class="chip" id="pre-uhis" onclick="applyPreset('uhis', this)">UHIS Phase 1 (554)</button>
    <button class="chip" id="pre-eha" onclick="applyPreset('eha', this)">EHA Gold Standard (314)</button>
    <button class="chip" id="pre-moh" onclick="applyPreset('moh', this)">MOH Conditional Wave (284)</button>
    <button class="chip" id="pre-2027" onclick="applyPreset('2027', this)">2027 Renewal Tsunami (492)</button>
    <button class="chip" id="pre-overdue" onclick="applyPreset('overdue', this)">Overdue Renewals (142)</button>
    <button class="chip" id="pre-mismatch" onclick="applyPreset('mismatch', this)">Registry Mismatches (61)</button>
    <button class="chip" id="pre-diag" onclick="applyPreset('diag', this)">High-Risk Labs &amp; Radiology (106)</button>
  </div>

  <!-- Filter Bar -->
  <div class="filter-bar">
    <div class="filter-group">
      <label for="fRegion">Region / UHIS Phase</label>
      <select id="fRegion" onchange="onFilterChange()"></select>
    </div>
    <div class="filter-group">
      <label for="fGov">Governorate (27)</label>
      <select id="fGov" onchange="onFilterChange()"></select>
    </div>
    <div class="filter-group">
      <label for="fEntity">Administrative Entity</label>
      <select id="fEntity" onchange="onFilterChange()"></select>
    </div>
    <div class="filter-group">
      <label for="fCategory">Facility Category</label>
      <select id="fCategory" onchange="onFilterChange()"></select>
    </div>
    <div class="filter-group">
      <label for="fTier">Accreditation Tier</label>
      <select id="fTier" onchange="onFilterChange()"></select>
    </div>
  </div>

  <!-- 6 Live KPI Cards -->
  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Filtered Facilities</div>
      <div class="kpi-val" id="kTotal">—</div>
      <div class="kpi-sub" id="kTotalSub">—</div>
    </div>
    <div class="kpi-card k-full">
      <div class="kpi-label">Full Accreditation Rate</div>
      <div class="kpi-val" id="kFull">—</div>
      <div class="kpi-sub" id="kFullSub">—</div>
    </div>
    <div class="kpi-card k-cond">
      <div class="kpi-label">Conditional Rate</div>
      <div class="kpi-val" id="kCond">—</div>
      <div class="kpi-sub" id="kCondSub">—</div>
    </div>
    <div class="kpi-card k-ref">
      <div class="kpi-label">Adverse Rate (Refused/Exp.)</div>
      <div class="kpi-val" id="kAdv">—</div>
      <div class="kpi-sub" id="kAdvSub">—</div>
    </div>
    <div class="kpi-card k-teal">
      <div class="kpi-label">2027 Renewal Surge</div>
      <div class="kpi-val" id="k2027">—</div>
      <div class="kpi-sub" id="k2027Sub">—</div>
    </div>
    <div class="kpi-card k-exp">
      <div class="kpi-label">Registry Integrity</div>
      <div class="kpi-val" id="kInteg">—</div>
      <div class="kpi-sub" id="kIntegSub">—</div>
    </div>
  </div>

  <!-- Tabs -->
  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('overview', this)">1. Executive Funnel &amp; Entity Paradox</button>
    <button class="tab-btn" onclick="switchTab('geo', this)">2. Egypt Map &amp; UHIS Equity</button>
    <button class="tab-btn" onclick="switchTab('pipeline', this)">3. Growth &amp; 2027 Renewal Tsunami</button>
    <button class="tab-btn" onclick="switchTab('governance', this)">4. Cycles, Editions &amp; Governance</button>
    <button class="tab-btn" onclick="switchTab('directory', this)">5. Facility Explorer &amp; Search</button>
  </div>

  <!-- TAB 1: Overview & Entity Paradox -->
  <div id="tab-overview" class="tab-panel active">
    <div class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Accreditation Outcome Funnel (Click Any Slice to Filter)</h2>
            <p class="card-sub">Full vs. Conditional Accreditation vs. Adverse Outcomes across active filter slice.</p>
          </div>
        </div>
        <div id="chartTierDonut" class="plot-box"></div>
        <div class="takeaway">
          <strong>Key Insight:</strong> Nationally, 87.8% of facilities hold accreditation (55.2% Full + 32.5% Conditional), while 10.7% face adverse outcomes (6.9% Refused/Suspended + 3.8% Expired/Cancelled).
        </div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">The Curative Paradox: Granular Entity Mix (Click Bar to Drill)</h2>
            <p class="card-sub">Breaking raw 'curative' apart exposes EHA (85.4% Full) vs. MOH (1.8% Full / 91.2% Conditional).</p>
          </div>
        </div>
        <div id="chartEntityMix" class="plot-box"></div>
        <div class="takeaway">
          <strong>Key Insight:</strong> Aggregating Public Curative hides the largest operational divide in Egypt's registry: EHA units in UHIS lead in Full Accreditation, whereas MOH entrants are overwhelmingly Conditional.
        </div>
      </div>
    </div>
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Facility Category Outcome Composition &amp; Adverse Risk (Click Category to Filter)</h2>
          <p class="card-sub">Only Primary Care and Hospitals receive Conditional Accreditation (0% across all other 7 categories).</p>
        </div>
      </div>
      <div id="chartCategoryMix" class="plot-box"></div>
      <div class="takeaway">
        <strong>Key Insight:</strong> Laboratories (39.4% adverse) and Radiology Centers (28.6% adverse) face binary pass/fail outcomes with the highest rejection/expiration risk in the registry.
      </div>
    </div>
  </div>

  <!-- TAB 2: Egypt Interactive Map & UHIS Equity -->
  <div id="tab-geo" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Interactive Egypt 27-Governorate Map (Click Any Bubble to Filter)</h2>
            <p class="card-sub">Bubble size = facility count. Switch color mode between Full Accreditation % and Regional Policy Group.</p>
          </div>
          <select id="mapColorMode" onchange="renderGeo()" style="padding:5px 9px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.81rem;">
            <option value="full_pct">Color by Full Accreditation %</option>
            <option value="region">Color by UHIS / Region Group</option>
          </select>
        </div>
        <div id="chartEgyptMap" class="plot-tall"></div>
        <div class="takeaway">
          <strong>Key Insight:</strong> The 6 UHIS Phase 1 governorates (22% of Egypt's governorates) account for 48.4% of facilities (554) and achieve 79.6% Full Accreditation vs. 26.1% across the other 18 non-Cairo governorates.
        </div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Top Governorates Volume &amp; Accreditation Quality (Click Bar to Filter)</h2>
            <p class="card-sub">Ranked by facility count within active filter; color-coded by UHIS Phase 1 / Greater Cairo / Other.</p>
          </div>
        </div>
        <div id="chartTopGovs" class="plot-tall"></div>
        <div class="takeaway">
          <strong>Key Insight:</strong> Top 10 governorates hold 73.4% of all facilities while the bottom 10 combined hold just 11.3% (Red Sea: 3, New Valley: 4, Matrouh: 6, North Sinai: 6).
        </div>
      </div>
    </div>
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Governorate &times; Facility Category Specialization Heatmap (Top 12 Governorates)</h2>
          <p class="card-sub">Hover any cell to see exact counts and row share %. Highlights service gaps (e.g., Aswan 0 Radiology, Alexandria 0 Pharmacies).</p>
        </div>
      </div>
      <div id="chartGovCatHeat" class="plot-box"></div>
    </div>
  </div>

  <!-- TAB 3: Growth & 2027 Renewal Tsunami -->
  <div id="tab-pipeline" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Annual Registration Expansion (2019–2026)</h2>
            <p class="card-sub">Toggle breakdown to see the Non-UHIS pivot (68.4% in 2025–26) and Private surge (+168% in 2026).</p>
          </div>
          <select id="regSplitMode" onchange="renderPipeline()" style="padding:5px 9px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.81rem;">
            <option value="uhis">Split: UHIS Phase 1 vs. Non-UHIS</option>
            <option value="macro">Split: Public vs. Private</option>
            <option value="tier">Split: Accreditation Tier</option>
          </select>
        </div>
        <div id="chartRegGrowth" class="plot-box"></div>
        <div class="takeaway">
          <strong>Key Insight:</strong> Registrations expanded 11.7&times; from 31 (2019) to 362 (2026). Private registrations jumped from 68 (2025) to 182 (2026), reaching parity with Public registrations (180).
        </div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Quarterly Re-Accreditation Pipeline (Click Any Quarter to Drill Down)</h2>
            <p class="card-sub">Scheduled renewals for accredited facilities (2026Q1–2029Q4), exposing the 2027 Q1–Q3 tsunami.</p>
          </div>
        </div>
        <div id="chartQuarterWave" class="plot-box"></div>
        <div class="takeaway">
          <strong>Key Insight:</strong> 492 facilities are due in 2027 (peaking at 166 in 2027Q2—3.5&times; steady-state load) as 1-year MOH conditional cycles collide with 3-year Full renewals.
        </div>
      </div>
    </div>

    <div class="card">
      <div class="drill-banner">
        <div>
          <strong>Quarter Renewal Drill-Down:</strong>
          <span id="qDrillLabel" style="font-weight:800; color:var(--navy);">2027Q2 (Peak Quarter — click any bar above to change)</span>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
          <button class="chip" onclick="selectQuarter('2026Q4')">2026Q4</button>
          <button class="chip" onclick="selectQuarter('2027Q1')">2027Q1</button>
          <button class="chip active" onclick="selectQuarter('2027Q2')">2027Q2 (Peak)</button>
          <button class="chip" onclick="selectQuarter('2027Q3')">2027Q3</button>
          <button class="chip" onclick="selectQuarter('ALL')">Show All Quarters</button>
        </div>
      </div>
      <div style="overflow-x:auto; max-height:300px; overflow-y:auto;">
        <table id="qDrillTable">
          <thead>
            <tr>
              <th>Facility Name (Arabic)</th><th>Governorate</th><th>Entity</th><th>Category</th><th>Tier</th><th>Re-Accreditation Date</th><th>Validity (Days)</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- TAB 4: Cycles, Editions & Governance -->
  <div id="tab-governance" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Accreditation Cycle Duration by Tier (Days)</h2>
            <p class="card-sub">Full Accreditation median = 1,095 days (3 yrs) vs. Conditional = 364 days (1 yr); Mann-Whitney p = 5.1e-154.</p>
          </div>
        </div>
        <div id="chartValidityBox" class="plot-box"></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">Outcomes by GAHAR Standards Edition (yearOfIssue)</h2>
            <p class="card-sub">2025 edition accounts for 325 of 372 Conditional Accreditations (68.0% conditional rate; &chi;&sup2;=501.5, V=0.39).</p>
          </div>
        </div>
        <div id="chartEditions" class="plot-box"></div>
      </div>
    </div>
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Registry Data-Governance Audit Breakdown (Active Filter Slice)</h2>
          <p class="card-sub">Quantifies exact actionable registry hygiene issues: status/active contradictions, overdue renewals, date inversions, and duplicate names.</p>
        </div>
      </div>
      <div id="chartGovernance" class="plot-box" style="height:290px;"></div>
    </div>
  </div>

  <!-- TAB 5: Facility Directory & Drill-Down -->
  <div id="tab-directory" class="tab-panel">
    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">Interactive Facility Directory (Real-Time Search Across Filtered Records)</h2>
          <p class="card-sub">Search Arabic names, registration numbers, governorates, or notes. Combine with top filters or anomaly toggles.</p>
        </div>
      </div>
      <div class="dir-controls">
        <input type="text" id="dirSearch" class="search-input" placeholder="Search facility name (Arabic), registration #, governorate, entity, or notes..." oninput="dirPage=1; renderDirectory()" />
        <select id="dirAnomaly" onchange="dirPage=1; renderDirectory()" style="padding:8px 10px;border:1px solid #CBD5E1;border-radius:7px;font-size:0.84rem;">
          <option value="all">All Filtered Facilities</option>
          <option value="mismatch">Status / isActive Mismatches Only</option>
          <option value="overdue">Overdue Accredited Renewals Only</option>
          <option value="date_anom">Date-Order Anomalies Only</option>
          <option value="dup">Duplicate Facility Names Only</option>
        </select>
      </div>
      <div style="overflow-x:auto;">
        <table id="dirTable">
          <thead>
            <tr>
              <th>ID</th><th>Facility Name (Arabic)</th><th>Governorate</th><th>Entity</th><th>Category</th><th>Tier</th><th>Status</th><th>Reg. Date</th><th>Re-Acc. Date</th><th>Flags</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
      <div class="pagination">
        <span id="dirCountInfo">—</span>
        <div style="display:flex; gap:8px;">
          <button class="btn btn-light" style="border:1px solid #CBD5E1;" onclick="changePage(-1)">&larr; Prev</button>
          <button class="btn btn-light" style="border:1px solid #CBD5E1;" onclick="changePage(1)">Next &rarr;</button>
        </div>
      </div>
    </div>
  </div>

  <footer>
    GAHAR Healthcare Facilities Accreditation Analytics (Egypt) &middot; Requirement 5 Interactive Dashboard (Member 4: Kareem Alaa) &middot; Reproducibly built via <code>src/prepare_data.py</code> &amp; <code>src/build_dashboard.py</code>
  </footer>
</div>

<script>
__PLOTLY_JS__
</script>
<script>
const RECORDS = __RECORDS_JSON__;
const GOV_COORDS = __GOV_COORDS_JSON__;
const EGYPT_BORDER = __EGYPT_BORDER_JSON__;
const NILE = __NILE_JSON__;

const TIERS = ['Full Accreditation', 'Conditional Accreditation', 'Expired / Cancelled', 'Refused / Suspended', 'Unspecified'];
const TIER_COLORS = {
  'Full Accreditation': '#0F766E',
  'Conditional Accreditation': '#D97706',
  'Expired / Cancelled': '#6366F1',
  'Refused / Suspended': '#DC2626',
  'Unspecified': '#94A3B8'
};
const REGION_COLORS = {
  'UHIS Phase 1 (6 Govs)': '#0D9488',
  'Greater Cairo (3 Govs)': '#1D4ED8',
  'Other 18 Governorates': '#64748B',
  'Unspecified': '#94A3B8'
};

let presetExtra = null; // '2027' | 'overdue' | 'mismatch' | 'diag' | null
let selectedQuarter = '2027Q2';
let dirPage = 1;
const PAGE_SIZE = 25;
let filteredRecords = RECORDS;

function populateDropdown(id, values, allLabel) {
  const sel = document.getElementById(id);
  sel.innerHTML = `<option value="ALL">${allLabel}</option>` +
    values.map(v => `<option value="${v}">${v}</option>`).join('');
}

function initFilters() {
  const uniq = key => [...new Set(RECORDS.map(r => r[key]).filter(Boolean))].sort();
  populateDropdown('fRegion', ['UHIS Phase 1 (6 Govs)', 'Greater Cairo (3 Govs)', 'Other 18 Governorates', 'Unspecified'], 'All Regions (Egypt)');
  populateDropdown('fGov', uniq('gov'), 'All 27 Governorates');
  populateDropdown('fEntity', uniq('ent'), 'All Administrative Entities');
  populateDropdown('fCategory', uniq('cat'), 'All Facility Categories');
  populateDropdown('fTier', TIERS, 'All Accreditation Tiers');
}

function setActiveChip(btn) {
  document.querySelectorAll('.preset-strip .chip').forEach(c => c.classList.remove('active'));
  if (btn) btn.classList.add('active');
}

function applyPreset(name, btn) {
  document.getElementById('fRegion').value = 'ALL';
  document.getElementById('fGov').value = 'ALL';
  document.getElementById('fEntity').value = 'ALL';
  document.getElementById('fCategory').value = 'ALL';
  document.getElementById('fTier').value = 'ALL';
  presetExtra = null;

  if (name === 'uhis') document.getElementById('fRegion').value = 'UHIS Phase 1 (6 Govs)';
  else if (name === 'eha') document.getElementById('fEntity').value = 'Egypt Healthcare Authority (EHA)';
  else if (name === 'moh') document.getElementById('fEntity').value = 'Ministry of Health (MOH)';
  else if (name === '2027') presetExtra = '2027';
  else if (name === 'overdue') presetExtra = 'overdue';
  else if (name === 'mismatch') presetExtra = 'mismatch';
  else if (name === 'diag') presetExtra = 'diag';

  setActiveChip(btn);
  dirPage = 1;
  refreshAll();
}

function resetAll() {
  applyPreset('all', document.getElementById('pre-all'));
  document.getElementById('dirSearch').value = '';
  document.getElementById('dirAnomaly').value = 'all';
  selectedQuarter = '2027Q2';
  refreshAll();
}

function onFilterChange() {
  presetExtra = null;
  setActiveChip(null);
  dirPage = 1;
  refreshAll();
}

function getFiltered() {
  const reg = document.getElementById('fRegion').value;
  const gov = document.getElementById('fGov').value;
  const ent = document.getElementById('fEntity').value;
  const cat = document.getElementById('fCategory').value;
  const tier = document.getElementById('fTier').value;

  return RECORDS.filter(r => {
    if (reg !== 'ALL' && r.reg !== reg) return false;
    if (gov !== 'ALL' && r.gov !== gov) return false;
    if (ent !== 'ALL' && r.ent !== ent) return false;
    if (cat !== 'ALL' && r.cat !== cat) return false;
    if (tier !== 'ALL' && r.tier !== tier) return false;
    if (presetExtra === '2027' && r.rey !== 2027) return false;
    if (presetExtra === 'overdue' && !r.ovd) return false;
    if (presetExtra === 'mismatch' && !r.mis) return false;
    if (presetExtra === 'diag' && r.cat !== 'Laboratories' && r.cat !== 'Radiology Centers') return false;
    return true;
  });
}

function switchTab(tabId, btn) {
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + tabId).classList.add('active');
  btn.classList.add('active');
  setTimeout(() => window.dispatchEvent(new Event('resize')), 40);
}

function updateKPIs(rows) {
  const n = rows.length;
  const pct = x => n ? (x / n * 100).toFixed(1) + '%' : '0.0%';
  const nFull = rows.filter(r => r.tier === 'Full Accreditation').length;
  const nCond = rows.filter(r => r.tier === 'Conditional Accreditation').length;
  const nRef  = rows.filter(r => r.tier === 'Refused / Suspended').length;
  const nExp  = rows.filter(r => r.tier === 'Expired / Cancelled').length;
  const n2027 = rows.filter(r => r.rey === 2027).length;
  const nOvd  = rows.filter(r => r.ovd).length;
  const nMis  = rows.filter(r => r.mis).length;
  const nDat  = rows.filter(r => r.dan).length;
  const cleanCnt = rows.filter(r => !r.mis && !r.dan).length;

  document.getElementById('activeScopePill').textContent =
    `Showing: ${n.toLocaleString()} / ${RECORDS.length.toLocaleString()} Facilities (${(n/RECORDS.length*100).toFixed(1)}%)`;

  document.getElementById('kTotal').textContent = n.toLocaleString();
  const govs = new Set(rows.map(r => r.gov).filter(g => g !== 'Unspecified')).size;
  document.getElementById('kTotalSub').textContent = `Across ${govs} governorate(s) · ${(n/RECORDS.length*100).toFixed(1)}% of registry`;

  document.getElementById('kFull').textContent = pct(nFull);
  document.getElementById('kFullSub').textContent = `${nFull.toLocaleString()} facilities (National avg: 55.2%)`;

  document.getElementById('kCond').textContent = pct(nCond);
  document.getElementById('kCondSub').textContent = `${nCond.toLocaleString()} facilities (National avg: 32.5%)`;

  document.getElementById('kAdv').textContent = pct(nRef + nExp);
  document.getElementById('kAdvSub').textContent = `${nRef} Refused/Susp. · ${nExp} Expired/Canc.`;

  document.getElementById('k2027').textContent = n2027.toLocaleString();
  document.getElementById('k2027Sub').textContent = `Due in 2027 · ${nOvd} accredited already overdue`;

  document.getElementById('kInteg').textContent = pct(cleanCnt);
  document.getElementById('kIntegSub').textContent = `${nMis} status mismatches · ${nDat} date inversions`;
}

function renderOverview(rows) {
  // 1. Tier Donut
  const counts = TIERS.map(t => rows.filter(r => r.tier === t).length);
  Plotly.newPlot('chartTierDonut', [{
    labels: TIERS, values: counts, type: 'pie', hole: 0.48, sort: false,
    marker: { colors: TIERS.map(t => TIER_COLORS[t]) },
    textinfo: 'label+percent', textposition: 'outside',
    hovertemplate: '<b>%{label}</b><br>Facilities: %{value:,} (%{percent})<extra></extra>'
  }], {
    margin: {t: 25, r: 25, b: 25, l: 25},
    showlegend: false,
    annotations: [{
      text: `<b>${rows.length.toLocaleString()}</b><br>Facilities`,
      x: 0.5, y: 0.5, showarrow: false, font: {size: 15, color: '#0F2942'}
    }]
  }, {responsive: true, displayModeBar: false});

  document.getElementById('chartTierDonut').on('plotly_click', ev => {
    if (ev.points && ev.points.length) {
      document.getElementById('fTier').value = ev.points[0].label;
      onFilterChange();
    }
  });

  // 2. Entity Stacked 100% Bar (top 8 entities by volume in current slice)
  const entMap = {};
  rows.forEach(r => { entMap[r.ent] = (entMap[r.ent] || 0) + 1; });
  const topEnts = Object.entries(entMap).sort((a,b) => b[1] - a[1]).slice(0, 8).map(x => x[0]).reverse();
  const entTraces = TIERS.map(t => ({
    y: topEnts.map(e => `${e} (${entMap[e]})`),
    x: topEnts.map(e => +(rows.filter(r => r.ent === e && r.tier === t).length / entMap[e] * 100).toFixed(1)),
    customdata: topEnts,
    name: t, type: 'bar', orientation: 'h',
    marker: { color: TIER_COLORS[t] },
    hovertemplate: '<b>%{customdata}</b><br>' + t + ': %{x:.1f}%<extra></extra>'
  }));
  Plotly.newPlot('chartEntityMix', entTraces, {
    barmode: 'stack',
    margin: {t: 14, r: 16, b: 42, l: 210},
    xaxis: { title: 'Share (%)', range: [0, 100], gridcolor: '#E2E8F0' },
    legend: { orientation: 'h', y: 1.13, font: {size: 10} },
    plot_bgcolor: '#FFFFFF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});

  document.getElementById('chartEntityMix').on('plotly_click', ev => {
    if (ev.points && ev.points.length) {
      document.getElementById('fEntity').value = ev.points[0].customdata;
      onFilterChange();
    }
  });

  // 3. Category 100% Outcome Mix
  const catMap = {};
  rows.forEach(r => { catMap[r.cat] = (catMap[r.cat] || 0) + 1; });
  const cats = Object.entries(catMap).sort((a,b) => b[1] - a[1]).map(x => x[0]).reverse();
  const catTraces = TIERS.map(t => ({
    y: cats.map(c => `${c} (n=${catMap[c]})`),
    x: cats.map(c => +(rows.filter(r => r.cat === c && r.tier === t).length / catMap[c] * 100).toFixed(1)),
    customdata: cats,
    name: t, type: 'bar', orientation: 'h',
    marker: { color: TIER_COLORS[t] },
    hovertemplate: '<b>%{customdata}</b><br>' + t + ': %{x:.1f}%<extra></extra>'
  }));
  Plotly.newPlot('chartCategoryMix', catTraces, {
    barmode: 'stack',
    margin: {t: 14, r: 20, b: 42, l: 220},
    xaxis: { title: 'Share of Category Facilities (%)', range: [0, 100], gridcolor: '#E2E8F0' },
    legend: { orientation: 'h', y: 1.12, font: {size: 11} },
    plot_bgcolor: '#FFFFFF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});

  document.getElementById('chartCategoryMix').on('plotly_click', ev => {
    if (ev.points && ev.points.length) {
      document.getElementById('fCategory').value = ev.points[0].customdata;
      onFilterChange();
    }
  });
}

function renderGeo() {
  const rows = filteredRecords;
  const colorMode = document.getElementById('mapColorMode').value;

  // Aggregate by governorate
  const govStats = {};
  rows.forEach(r => {
    if (!GOV_COORDS[r.gov]) return;
    if (!govStats[r.gov]) govStats[r.gov] = { gov: r.gov, reg: r.reg, total: 0, full: 0, cond: 0, adv: 0 };
    govStats[r.gov].total++;
    if (r.tier === 'Full Accreditation') govStats[r.gov].full++;
    else if (r.tier === 'Conditional Accreditation') govStats[r.gov].cond++;
    else if (r.tier === 'Refused / Suspended' || r.tier === 'Expired / Cancelled') govStats[r.gov].adv++;
  });
  const gArr = Object.values(govStats);

  const traces = [
    {
      x: EGYPT_BORDER.lon, y: EGYPT_BORDER.lat,
      mode: 'lines', fill: 'toself', fillcolor: '#F8FAFC',
      line: { color: '#94A3B8', width: 1.8 }, hoverinfo: 'skip', showlegend: false
    },
    {
      x: NILE.lon, y: NILE.lat,
      mode: 'lines', line: { color: '#93C5FD', width: 2.2 }, hoverinfo: 'skip', showlegend: false
    }
  ];

  if (colorMode === 'full_pct') {
    traces.push({
      x: gArr.map(g => GOV_COORDS[g.gov][0]),
      y: gArr.map(g => GOV_COORDS[g.gov][1]),
      text: gArr.map(g => g.total >= 35 ? g.gov : ''),
      textposition: 'top center',
      textfont: { size: 9.5, color: '#0F2942' },
      customdata: gArr.map(g => [g.gov, g.total, (g.full/g.total*100).toFixed(1), (g.cond/g.total*100).toFixed(1), (g.adv/g.total*100).toFixed(1), g.reg]),
      mode: 'markers+text',
      marker: {
        size: gArr.map(g => Math.max(9, Math.sqrt(g.total) * 3.1)),
        color: gArr.map(g => g.full / g.total * 100),
        colorscale: [[0, '#DC2626'], [0.45, '#F59E0B'], [1, '#0F766E']],
        cmin: 0, cmax: 100,
        colorbar: { title: 'Full %', thickness: 12, len: 0.65 },
        line: { color: '#FFFFFF', width: 1.4 }, opacity: 0.9
      },
      hovertemplate: '<b>%{customdata[0]}</b> (%{customdata[5]})<br>Facilities: <b>%{customdata[1]}</b><br>Full: %{customdata[2]}% · Cond.: %{customdata[3]}% · Adverse: %{customdata[4]}%<extra></extra>',
      showlegend: false
    });
  } else {
    ['UHIS Phase 1 (6 Govs)', 'Greater Cairo (3 Govs)', 'Other 18 Governorates'].forEach(rg => {
      const sub = gArr.filter(g => g.reg === rg);
      traces.push({
        name: rg,
        x: sub.map(g => GOV_COORDS[g.gov][0]),
        y: sub.map(g => GOV_COORDS[g.gov][1]),
        text: sub.map(g => g.total >= 35 ? g.gov : ''),
        textposition: 'top center',
        textfont: { size: 9.5, color: '#0F2942' },
        customdata: sub.map(g => [g.gov, g.total, (g.full/g.total*100).toFixed(1), (g.cond/g.total*100).toFixed(1), (g.adv/g.total*100).toFixed(1), g.reg]),
        mode: 'markers+text',
        marker: {
          size: sub.map(g => Math.max(9, Math.sqrt(g.total) * 3.1)),
          color: REGION_COLORS[rg],
          line: { color: '#FFFFFF', width: 1.4 }, opacity: 0.9
        },
        hovertemplate: '<b>%{customdata[0]}</b> (%{customdata[5]})<br>Facilities: <b>%{customdata[1]}</b><br>Full: %{customdata[2]}% · Cond.: %{customdata[3]}%<extra></extra>'
      });
    });
  }

  Plotly.newPlot('chartEgyptMap', traces, {
    margin: {t: 10, r: 10, b: 20, l: 10},
    xaxis: { range: [24.4, 37.3], visible: false },
    yaxis: { range: [21.5, 32.2], visible: false, scaleanchor: 'x', scaleratio: 1.08 },
    legend: { orientation: 'h', y: 1.05 },
    plot_bgcolor: '#EFF6FF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});

  document.getElementById('chartEgyptMap').on('plotly_click', ev => {
    if (ev.points && ev.points.length && ev.points[0].customdata) {
      document.getElementById('fGov').value = ev.points[0].customdata[0];
      onFilterChange();
    }
  });

  // Top 15 Governorates Bar
  const top15 = gArr.slice().sort((a,b) => b.total - a.total).slice(0, 15).reverse();
  Plotly.newPlot('chartTopGovs', [{
    y: top15.map(g => g.gov),
    x: top15.map(g => g.total),
    text: top15.map(g => `${g.total} (${(g.full/g.total*100).toFixed(0)}% Full)`),
    textposition: 'outside',
    type: 'bar', orientation: 'h',
    marker: { color: top15.map(g => REGION_COLORS[g.reg]) },
    hovertemplate: '<b>%{y}</b><br>Facilities: %{x}<extra></extra>'
  }], {
    margin: {t: 14, r: 85, b: 42, l: 115},
    xaxis: { title: 'Registered Facilities', rangemode: 'tozero', gridcolor: '#E2E8F0' },
    plot_bgcolor: '#FFFFFF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});

  document.getElementById('chartTopGovs').on('plotly_click', ev => {
    if (ev.points && ev.points.length) {
      document.getElementById('fGov').value = ev.points[0].y;
      onFilterChange();
    }
  });

  // Governorate x Category Heatmap (Top 12)
  const top12G = gArr.slice().sort((a,b) => b.total - a.total).slice(0, 12).map(g => g.gov);
  const cats7 = ['Primary Care Units', 'Hospitals', 'Pharmacies', 'Day Surgery / Medical Centers', 'Laboratories', 'Private Clinics', 'Radiology Centers'];
  const shortCats = ['Primary Care', 'Hospitals', 'Pharmacies', 'Day Surgery', 'Laboratories', 'Private Clinics', 'Radiology'];
  const zMat = top12G.map(g => {
    const gRows = rows.filter(r => r.gov === g);
    return cats7.map(c => gRows.filter(r => r.cat === c).length);
  });
  Plotly.newPlot('chartGovCatHeat', [{
    z: zMat, x: shortCats, y: top12G,
    type: 'heatmap', colorscale: 'YlGnBu',
    text: zMat.map(r => r.map(v => String(v))),
    texttemplate: '%{text}',
    hovertemplate: '<b>%{y}</b> &middot; %{x}<br>Facilities: <b>%{z}</b><extra></extra>'
  }], {
    margin: {t: 14, r: 20, b: 55, l: 115},
    yaxis: { autorange: 'reversed' }
  }, {responsive: true, displayModeBar: false});
}

function selectQuarter(q) {
  selectedQuarter = q;
  document.querySelectorAll('#tab-pipeline .chip').forEach(c => {
    c.classList.toggle('active', c.textContent.startsWith(q) || (q === 'ALL' && c.textContent.startsWith('Show All')));
  });
  renderQuarterDrill();
}

function renderPipeline() {
  const rows = filteredRecords;
  const splitMode = document.getElementById('regSplitMode').value;
  const yrs = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026];
  const regRows = rows.filter(r => r.rgy);

  let regTraces = [];
  if (splitMode === 'uhis') {
    regTraces = [
      { name: 'UHIS Phase 1 (6 Govs)', x: yrs, y: yrs.map(y => regRows.filter(r => r.rgy === y && r.uhis).length), type: 'bar', marker: {color: '#0D9488'} },
      { name: 'Non-UHIS (21 Govs)', x: yrs, y: yrs.map(y => regRows.filter(r => r.rgy === y && !r.uhis).length), type: 'bar', marker: {color: '#0F2942'} }
    ];
  } else if (splitMode === 'macro') {
    regTraces = [
      { name: 'Public / State', x: yrs, y: yrs.map(y => regRows.filter(r => r.rgy === y && r.mac === 'Public / State').length), type: 'bar', marker: {color: '#2B5B84'} },
      { name: 'Private / Enterprise', x: yrs, y: yrs.map(y => regRows.filter(r => r.rgy === y && r.mac === 'Private / Enterprise').length), type: 'bar', marker: {color: '#D97706'} }
    ];
  } else {
    regTraces = TIERS.map(t => ({
      name: t, x: yrs, y: yrs.map(y => regRows.filter(r => r.rgy === y && r.tier === t).length),
      type: 'bar', marker: {color: TIER_COLORS[t]}
    }));
  }

  Plotly.newPlot('chartRegGrowth', regTraces, {
    barmode: 'stack',
    margin: {t: 14, r: 16, b: 44, l: 50},
    xaxis: { title: 'Registration Year', type: 'category' },
    yaxis: { title: 'Facilities Registered', rangemode: 'tozero', gridcolor: '#E2E8F0' },
    legend: { orientation: 'h', y: 1.13 },
    plot_bgcolor: '#FFFFFF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});

  // Quarterly Re-Accreditation Wave (Accredited only, 2026Q1-2029Q4)
  const quarters = [];
  for (let y = 2026; y <= 2029; y++) for (let q = 1; q <= 4; q++) quarters.push(`${y}Q${q}`);
  const accRows = rows.filter(r => r.acc && r.req);

  Plotly.newPlot('chartQuarterWave', [
    {
      name: 'Conditional Accreditation', x: quarters,
      y: quarters.map(q => accRows.filter(r => r.req === q && r.tier === 'Conditional Accreditation').length),
      type: 'bar', marker: { color: '#D97706' }
    },
    {
      name: 'Full Accreditation', x: quarters,
      y: quarters.map(q => accRows.filter(r => r.req === q && r.tier === 'Full Accreditation').length),
      type: 'bar', marker: { color: '#0F766E' }
    }
  ], {
    barmode: 'stack',
    margin: {t: 14, r: 16, b: 56, l: 50},
    xaxis: { tickangle: -35, type: 'category' },
    yaxis: { title: 'Accredited Facilities Due', rangemode: 'tozero', gridcolor: '#E2E8F0' },
    legend: { orientation: 'h', y: 1.13 },
    plot_bgcolor: '#FFFFFF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});

  document.getElementById('chartQuarterWave').on('plotly_click', ev => {
    if (ev.points && ev.points.length) selectQuarter(ev.points[0].x);
  });

  renderQuarterDrill();
}

function renderQuarterDrill() {
  const rows = filteredRecords.filter(r => r.acc && r.req && (selectedQuarter === 'ALL' || r.req === selectedQuarter));
  rows.sort((a,b) => (a.red || '').localeCompare(b.red || ''));
  document.getElementById('qDrillLabel').textContent =
    selectedQuarter === 'ALL'
      ? `All Scheduled Quarters (${rows.length.toLocaleString()} accredited facilities)`
      : `${selectedQuarter} — ${rows.length.toLocaleString()} accredited facilities due`;

  const tb = document.querySelector('#qDrillTable tbody');
  tb.innerHTML = rows.slice(0, 120).map(r => `
    <tr>
      <td class="ar-cell">${r.name}</td>
      <td>${r.gov}</td><td>${r.ent}</td><td>${r.cat}</td>
      <td><span class="badge ${r.tier === 'Full Accreditation' ? 'b-full' : 'b-cond'}">${r.tier}</span></td>
      <td>${r.red || '—'}</td><td>${r.val != null ? r.val + ' d' : '—'}</td>
    </tr>
  `).join('') || '<tr><td colspan="7" style="text-align:center;color:#64748B;">No facilities match this quarter under current filters.</td></tr>';
}

function renderGovernance() {
  const rows = filteredRecords;
  const tiers4 = ['Full Accreditation', 'Conditional Accreditation', 'Expired / Cancelled', 'Refused / Suspended'];
  const boxTraces = tiers4.map(t => ({
    y: rows.filter(r => r.tier === t && r.val != null).map(r => r.val),
    name: t.replace(' Accreditation', ''),
    type: 'box', boxmean: true,
    marker: { color: TIER_COLORS[t] }
  }));
  Plotly.newPlot('chartValidityBox', boxTraces, {
    margin: {t: 14, r: 16, b: 42, l: 55},
    yaxis: { title: 'Validity Duration (Days)', rangemode: 'tozero', gridcolor: '#E2E8F0' },
    showlegend: false,
    plot_bgcolor: '#FFFFFF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});

  const eds = [2021, 2022, 2025, 2026];
  const edTraces = TIERS.map(t => ({
    name: t,
    x: eds.map(String),
    y: eds.map(y => {
      const tot = rows.filter(r => r.yoi === y).length;
      return tot ? +(rows.filter(r => r.yoi === y && r.tier === t).length / tot * 100).toFixed(1) : 0;
    }),
    type: 'bar', marker: { color: TIER_COLORS[t] }
  }));
  Plotly.newPlot('chartEditions', edTraces, {
    barmode: 'stack',
    margin: {t: 14, r: 16, b: 44, l: 50},
    xaxis: { title: 'Standards Edition Year (yearOfIssue)', type: 'category' },
    yaxis: { title: 'Share (%)', range: [0, 100], gridcolor: '#E2E8F0' },
    legend: { orientation: 'h', y: 1.14, font: {size: 10} },
    plot_bgcolor: '#FFFFFF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});

  const govMetrics = [
    { label: 'Overdue Accredited Renewals (< Dec 2026)', val: rows.filter(r => r.ovd).length, col: '#D97706' },
    { label: 'Status vs. isActive Mismatches', val: rows.filter(r => r.mis).length, col: '#DC2626' },
    { label: 'Date-Order Inversions (lastCycle < reg)', val: rows.filter(r => r.dan).length, col: '#6366F1' },
    { label: 'Missing Registration / Renewal Dates', val: rows.filter(r => !r.rgd || !r.red).length, col: '#0F2942' },
    { label: 'Duplicate Cleaned Facility Names', val: rows.filter(r => r.dup).length, col: '#0D9488' }
  ].reverse();
  Plotly.newPlot('chartGovernance', [{
    y: govMetrics.map(m => m.label),
    x: govMetrics.map(m => m.val),
    text: govMetrics.map(m => `${m.val} (${rows.length ? (m.val/rows.length*100).toFixed(1) : 0}%)`),
    textposition: 'outside',
    type: 'bar', orientation: 'h',
    marker: { color: govMetrics.map(m => m.col) }
  }], {
    margin: {t: 10, r: 75, b: 38, l: 275},
    xaxis: { title: 'Affected Facilities', rangemode: 'tozero', gridcolor: '#E2E8F0' },
    plot_bgcolor: '#FFFFFF', paper_bgcolor: '#FFFFFF'
  }, {responsive: true, displayModeBar: false});
}

function tierBadgeClass(t) {
  if (t === 'Full Accreditation') return 'b-full';
  if (t === 'Conditional Accreditation') return 'b-cond';
  if (t === 'Expired / Cancelled') return 'b-exp';
  if (t === 'Refused / Suspended') return 'b-ref';
  return 'b-uns';
}

function getDirRows() {
  const q = document.getElementById('dirSearch').value.trim().toLowerCase();
  const anom = document.getElementById('dirAnomaly').value;
  return filteredRecords.filter(r => {
    if (anom === 'mismatch' && !r.mis) return false;
    if (anom === 'overdue' && !r.ovd) return false;
    if (anom === 'date_anom' && !r.dan) return false;
    if (anom === 'dup' && !r.dup) return false;
    if (q) {
      const hay = `${r.id} ${r.name} ${r.gov} ${r.ent} ${r.cat} ${r.st} ${r.rgn} ${r.note}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function renderDirectory() {
  const rows = getDirRows();
  const totalPages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  if (dirPage > totalPages) dirPage = totalPages;
  const start = (dirPage - 1) * PAGE_SIZE;
  const pageRows = rows.slice(start, start + PAGE_SIZE);

  document.getElementById('dirCountInfo').textContent =
    `Showing ${rows.length ? start + 1 : 0}–${Math.min(start + PAGE_SIZE, rows.length)} of ${rows.length.toLocaleString()} matching facilities (Page ${dirPage} of ${totalPages})`;

  const tb = document.querySelector('#dirTable tbody');
  tb.innerHTML = pageRows.map(r => {
    const flags = [
      r.mis ? '<span class="badge b-warn">Mismatch</span>' : '',
      r.ovd ? '<span class="badge b-cond">Overdue</span>' : '',
      r.dan ? '<span class="badge b-exp">Date Inv.</span>' : ''
    ].join('');
    return `
      <tr>
        <td>${r.id}</td>
        <td class="ar-cell">${r.name}</td>
        <td>${r.gov}</td>
        <td>${r.ent}</td>
        <td>${r.cat}</td>
        <td><span class="badge ${tierBadgeClass(r.tier)}">${r.tier}</span></td>
        <td>${r.st}</td>
        <td>${r.rgd || '—'}</td>
        <td>${r.red || '—'}</td>
        <td>${flags || '—'}</td>
      </tr>
    `;
  }).join('') || '<tr><td colspan="10" style="text-align:center;color:#64748B;">No matching facilities found.</td></tr>';
}

function changePage(delta) {
  const totalPages = Math.max(1, Math.ceil(getDirRows().length / PAGE_SIZE));
  dirPage = Math.max(1, Math.min(totalPages, dirPage + delta));
  renderDirectory();
}

function exportFilteredCSV() {
  const rows = getDirRows();
  const headers = ['id','nameAr_clean','governorate','region_group','entity','category','accreditation_tier','status_en','registrationDate','reAccreditationDate','validity_days','status_active_mismatch','is_overdue_renewal','date_order_anomaly'];
  const esc = v => `"${String(v ?? '').replace(/"/g, '""')}"`;
  const csv = '\uFEFF' + [headers.join(',')].concat(
    rows.map(r => [r.id, r.name, r.gov, r.reg, r.ent, r.cat, r.tier, r.st, r.rgd, r.red, r.val, r.mis, r.ovd, r.dan].map(esc).join(','))
  ).join('\n');
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `gahar_filtered_${rows.length}_facilities.csv`;
  a.click();
}

function refreshAll() {
  filteredRecords = getFiltered();
  updateKPIs(filteredRecords);
  renderOverview(filteredRecords);
  renderGeo();
  renderPipeline();
  renderGovernance();
  renderDirectory();
}

initFilters();
refreshAll();
</script>
</body>
</html>
"""


def build_dashboard(df: pd.DataFrame | None = None) -> Path:
    """Compile all 1,144 cleaned GAHAR facilities into a standalone interactive HTML dashboard."""
    if df is None:
        if PROCESSED_CSV.exists():
            df = pd.read_csv(PROCESSED_CSV)
        else:
            df = prepare_gahar_data(RAW_CSV, PROCESSED_CSV)

    records = []
    for row in df.itertuples(index=False):
        records.append({
            "id": int(row.id),
            "name": str(row.nameAr_clean),
            "gov": str(row.governorate_label),
            "reg": str(row.region_group),
            "uhis": bool(row.is_uhis_phase1),
            "ent": str(row.entity_en),
            "mac": str(row.sector_macro),
            "cat": str(row.category_label),
            "tier": str(row.accreditation_tier),
            "st": str(row.accreditation_status_en),
            "acc": bool(row.is_accredited_any),
            "rgd": None if pd.isna(row.registrationDate) else str(row.registrationDate)[:10],
            "red": None if pd.isna(row.reAccreditationDate) else str(row.reAccreditationDate)[:10],
            "rgy": None if pd.isna(row.registration_year) else int(row.registration_year),
            "rey": None if pd.isna(row.reaccreditation_year) else int(row.reaccreditation_year),
            "req": None if pd.isna(row.reaccreditation_quarter) else str(row.reaccreditation_quarter),
            "val": None if pd.isna(row.accreditation_validity_days) else int(row.accreditation_validity_days),
            "yoi": None if pd.isna(row.yearOfIssue_clean) else int(row.yearOfIssue_clean),
            "mis": bool(row.status_active_mismatch),
            "dan": bool(row.date_order_anomaly),
            "ovd": bool(row.is_overdue_renewal),
            "dup": bool(row.is_duplicate_name),
            "rgn": "" if pd.isna(row.registrationNumber) else str(row.registrationNumber),
            "note": "" if pd.isna(row.notes) else str(row.notes),
        })

    plotly_js = po.get_plotlyjs()
    html = (
        HTML_TEMPLATE
        .replace("__PLOTLY_JS__", plotly_js)
        .replace("__RECORDS_JSON__", json.dumps(records, ensure_ascii=False, separators=(",", ":")))
        .replace("__GOV_COORDS_JSON__", json.dumps(GOV_COORDS, separators=(",", ":")))
        .replace("__EGYPT_BORDER_JSON__", json.dumps({"lon": EGYPT_BORDER_LON, "lat": EGYPT_BORDER_LAT}, separators=(",", ":")))
        .replace("__NILE_JSON__", json.dumps({"lon": NILE_LON, "lat": NILE_LAT}, separators=(",", ":")))
    )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    DASHBOARD_HTML.write_text(html, encoding="utf-8")
    return DASHBOARD_HTML


if __name__ == "__main__":
    out = build_dashboard()
    print(f"Built standalone GAHAR interactive dashboard ({out.stat().st_size / (1024 * 1024):.2f} MB) -> {out}")
