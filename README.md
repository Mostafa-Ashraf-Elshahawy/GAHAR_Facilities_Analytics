# GAHAR Healthcare Facilities Accreditation Analytics (Egypt)

![Facilities](https://img.shields.io/badge/Facilities-1%2C144-0F2942?style=flat-square)
![Governorates](https://img.shields.io/badge/Governorates-27%20(All%20Egypt)-0D9488?style=flat-square)
![Cycles](https://img.shields.io/badge/Timeline-2019--2029%20Cycles-2B5B84?style=flat-square)
[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Open%20on%20Vercel-000000?style=flat-square&logo=vercel)](https://gahar-facilities-dashboard.vercel.app)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square)

> **Live Interactive Dashboard (`EN / العربية`):** **[https://gahar-facilities-dashboard.vercel.app](https://gahar-facilities-dashboard.vercel.app)** — Explore all `1,144` facilities live in your browser (interactive 27-governorate Egypt Map, Arabic/English toggle, instant search & filters, 2027 renewal drill-down, CSV export).

An end-to-end university **Data Analytics** team project (4 members) analyzing Egypt's accredited and registered healthcare facilities from the **General Authority for Healthcare Accreditation and Regulation (GAHAR)** public registry API, evaluating Universal Health Insurance System (**UHIS / التأمين الصحي الشامل**) readiness, entity-level quality gaps, compliance risk hotspots, and 2026–2029 re-accreditation workloads.

---

## Executive KPI Snapshot (`n = 1,144` Facilities · Snapshot Dec 2026)

| KPI Dimension | Metric | Observed Value | Headline Insight |
| :--- | :--- | :---: | :--- |
| **Accreditation Funnel** | Accredited Overall (Full + Conditional) | **87.8%** (`1,004`) | `55.2%` Full (`632`) · `32.5%` Conditional (`372`) · `10.7%` Adverse (`122`) |
| **The Curative Paradox** | EHA vs. MOH Full Accreditation Rate | **85.4% vs. 1.8%** | MOH holds `91.2%` Conditional (`259/284`) hidden inside raw `curative` sector |
| **Geographic Equity** | UHIS Phase 1 (6 Govs) Share & Full Rate | **48.4% / 79.6% Full** | Top 10 govs = `73.4%`; Bottom 10 = `11.3%` (`Red Sea: 3`, `New Valley: 4`) |
| **Compliance Risk** | Highest Adverse Outcome Categories | **Labs 39.4% · Rad 28.6%** | `0%` Conditional outside Primary Care & Hospitals (binary pass/fail) |
| **Growth & Pivot** | Annual Registrations (2019 → 2026) | **31 → 362 (11.7×)** | `68.4%` of 2025–26 entries are Non-UHIS; Private surged `+168%` in 2026 |
| **Renewal Bottleneck** | 2027 Renewal Surge & Overdue Backlog | **492 in 2027 · 142 overdue** | Peak `166` renewals in `2027Q2` (`3.5×` steady-state quarterly volume) |
| **Registry Governance** | Active Mismatches & Date Inversions | **61 & 38 rows** | `77.0%` (`47/61`) of expired/unspecified `isActive=True` rows are Private |

---

## Team Members & Assessment Coverage (100% Rubric)

| Member | ID | Assigned Requirement(s) | Weight | Status | Primary Deliverables |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **Mostafa Ashraf** | `692300252` | Req 2: Data Understanding & Quality | 15% | Completed | [`01_Data_Understanding.ipynb`](notebooks/01_Data_Understanding.ipynb), Charts `01–03`, Part 2 |
| **Abdelrahman Amin** | `692300282` | Req 1: Problem Definition & Req 6: Results | 25% | Completed | [`Executive_Summary.md`](reports/Executive_Summary.md), Parts 1 & 6 |
| **Yousef Abdellatif** | `692330249` | Req 3: Data Prep & Req 4: Methodology | 30% | Completed | [`02_Data_Preparation.ipynb`](notebooks/02_Data_Preparation.ipynb), [`03_Analytical_Methodology.ipynb`](notebooks/03_Analytical_Methodology.ipynb), [`prepare_data.py`](src/prepare_data.py), Parts 3 & 4 |
| **Kareem Alaa** | `692300273` | **Req 5: EDA & Visualization** | 15% | **Completed** | [**Live Dashboard (Vercel)**](https://gahar-facilities-dashboard.vercel.app), [`04_EDA_Visualization.ipynb`](notebooks/04_EDA_Visualization.ipynb), Charts `04–07`, [`GAHAR_Visual_Report.md`](reports/GAHAR_Visual_Report.md), Part 5 |
| **All 4 Members** | — | Req 7: Storytelling & Req 8: Reproducibility | 15% | Completed | [`Project_Documentation.docx`](documentation/Project_Documentation.docx), `src/`, `README.md`, `requirements.txt` |

See [`documentation/Team_Task_Distribution.pdf`](documentation/Team_Task_Distribution.pdf) for detailed role checklists.

---

> **Interactive Bilingual Dashboard (`EN / العربية`):**
> - **Live Web App (Vercel):** **[https://gahar-facilities-dashboard.vercel.app](https://gahar-facilities-dashboard.vercel.app)** — open directly from any device with zero setup.
> - **Offline Copy:** Open [`reports/GAHAR_Interactive_Dashboard.html`](reports/GAHAR_Interactive_Dashboard.html) locally in any browser (100% offline).
> - **Static Visual Report:** See [`reports/GAHAR_Visual_Report.md`](reports/GAHAR_Visual_Report.md) for the 4 focused static EDA charts (`04–07`).

---

## Dataset Source & Reproducible Workflow

- **Source:** General Authority for Healthcare Accreditation and Regulation (GAHAR), Egypt
- **Public API Endpoint:** `https://admin.gahar.gov.eg/api/Facilities?page=1&pageSize=2000`
- **Raw Snapshot:** `1,144` facilities × `24` raw fields (`data/raw/gahar_facilities_raw.json` & `.csv`)
- **Enriched Clean Dataset:** `1,144` facilities × `43` harmonized columns (`data/processed/gahar_facilities_clean.csv`)

### Quick Start — Reproduce Everything Locally
```bash
pip install -r requirements.txt

# 1. (Optional) Refresh live snapshot from GAHAR public API
python src/fetch_data.py

# 2. Run reproducible data cleaning & feature engineering -> data/processed/gahar_facilities_clean.csv
python src/prepare_data.py

# 3. Run statistical validation & regenerate all 7 300-DPI charts -> visualizations/ & reports/statistical_summary.json
python src/analytics_pipeline.py

# 4. Build standalone offline bilingual interactive dashboard -> reports/GAHAR_Interactive_Dashboard.html
python src/build_dashboard.py
```

---

## Repository Structure

```text
├── data/
│   ├── raw/
│   │   ├── gahar_facilities_raw.json           # Immutable API JSON snapshot with fetch metadata
│   │   └── gahar_facilities_raw.csv            # Flattened UTF-8-SIG raw snapshot (1,144 × 24)
│   └── processed/
│       └── gahar_facilities_clean.csv          # Standardized & enriched dataset (1,144 × 43)
├── documentation/
│   ├── Project_Documentation.docx              # Complete academic report (Parts 1–8 + 7 embedded figures)
│   ├── Team_Task_Distribution.pdf              # 4-member task split & execution plan
│   └── references/
│       └── Data Analytics Project Requirements.pdf
├── notebooks/
│   ├── 01_Data_Understanding.ipynb             # Req 2: Schema, missingness, anomalies & quality audit
│   ├── 02_Data_Preparation.ipynb               # Req 3: Bilingual cleaning, taxonomy & feature engineering
│   ├── 03_Analytical_Methodology.ipynb         # Req 4: Chi-square, Cramér's V, Mann-Whitney & Kruskal-Wallis
│   └── 04_EDA_Visualization.ipynb              # Req 5: Streamlined EDA (4 focused charts 04–07 + bilingual dashboard)
├── reports/
│   ├── GAHAR_Interactive_Dashboard.html        # Standalone offline bilingual (EN/AR) interactive dashboard
│   ├── GAHAR_Visual_Report.md                  # Organized EDA visual report with KPI scorecard
│   ├── Executive_Summary.md                    # Stakeholder findings & prioritized recommendations (Req 6/7)
│   └── statistical_summary.json                # Verified Chi-square, validity & concentration metrics
├── src/
│   ├── fetch_data.py                           # Live GAHAR API extractor
│   ├── prepare_data.py                         # Reproducible cleaning & feature engineering module
│   ├── analytics_pipeline.py                   # Statistical tests & 7-chart 300-DPI generator
│   └── build_dashboard.py                      # Offline bilingual Plotly HTML dashboard compiler
├── visualizations/
│   ├── 01_missing_values_diagnostic.png        # Req 2: Raw missingness & zero-variance schema audit
│   ├── 02_status_vs_active_consistency.png     # Req 2: 61 expired/unspecified active contradictions
│   ├── 03_governorate_and_sector_coverage.png  # Req 2: Initial governorate & sector volume profile
│   ├── 04_accreditation_and_entity_paradox.png # Req 5 (#1): National donut & Top 6 entities (EHA vs. MOH)
│   ├── 05_geography_and_uhis_readiness.png     # Req 5 (#2): Top 10 governorates & 3-tier regional gap
│   ├── 06_facility_types_and_risk_hotspots.png # Req 5 (#3): Facility types & Labs/Radiology risk hotspots
│   └── 07_growth_and_2027_renewal_wave.png     # Req 5 (#4): 2019–2026 growth & 2027 quarterly renewal wave
├── .gitignore
├── README.md
└── requirements.txt
```
