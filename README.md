# GAHAR Healthcare Facilities Accreditation Analytics (Egypt)

![Facilities](https://img.shields.io/badge/Facilities-1%2C144-0F2942?style=flat-square)
![Governorates](https://img.shields.io/badge/Governorates-27%20(All%20Egypt)-0D9488?style=flat-square)
![Cycles](https://img.shields.io/badge/Timeline-2019--2029%20Cycles-2B5B84?style=flat-square)
![Interactive Dashboard](https://img.shields.io/badge/Dashboard-Offline%20Interactive%20HTML-D97706?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square)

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
| **Kareem Alaa** | `692300273` | **Req 5: EDA & Visualization** | 15% | **Completed** | [`04_EDA_Visualization.ipynb`](notebooks/04_EDA_Visualization.ipynb), Charts `04–10`, [**Interactive Dashboard**](reports/GAHAR_Interactive_Dashboard.html), [`GAHAR_Visual_Report.md`](reports/GAHAR_Visual_Report.md), Part 5 |
| **All 4 Members** | — | Req 7: Storytelling & Req 8: Reproducibility | 15% | Completed | [`Project_Documentation.docx`](documentation/Project_Documentation.docx), `src/`, `README.md`, `requirements.txt` |

See [`documentation/Team_Task_Distribution.pdf`](documentation/Team_Task_Distribution.pdf) for detailed role checklists.

---

## Visual Highlights (Requirement 5 — EDA & Visualization)

### 1. Accreditation Funnel & The "Curative" Entity Paradox (EHA vs. MOH)
![Accreditation Funnel and Entity Paradox](visualizations/04_accreditation_funnel_and_entity_paradox.png)

### 2. National Geographic Equity & UHIS Phase 1 Readiness
![Geographic Equity and UHIS Readiness](visualizations/05_governorate_coverage_and_uhis_equity.png)

### 3. Quarterly Re-Accreditation Tsunami (`2026Q1–2029Q4`) & Overdue Backlog
![Re-Accreditation Pipeline](visualizations/08_reaccreditation_pipeline_2026_2029.png)

### 4. Governorate × Facility Category Specialization Matrix
![Governorate Category Heatmap](visualizations/10_gov_category_heatmap_and_risk_map.png)

> **Interactive Dashboard:** Open [`reports/GAHAR_Interactive_Dashboard.html`](reports/GAHAR_Interactive_Dashboard.html) directly in Chrome/Edge/Firefox (100% offline—zero server required) to explore the **interactive 27-governorate Egypt map**, 5 real-time cross-filters, 8 quick-story presets, 6 dynamic KPI cards, **2027 quarterly renewal drill-down**, Arabic/English facility search, and filtered CSV export.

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

# 3. Run statistical validation & regenerate all 10 300-DPI charts -> visualizations/ & reports/statistical_summary.json
python src/analytics_pipeline.py

# 4. Build standalone offline interactive dashboard -> reports/GAHAR_Interactive_Dashboard.html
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
│   ├── Project_Documentation.docx              # Complete academic report (Parts 1–8 + 10 figures)
│   ├── Team_Task_Distribution.pdf              # 4-member task split & execution plan
│   └── references/
│       └── Data Analytics Project Requirements.pdf
├── notebooks/
│   ├── 01_Data_Understanding.ipynb             # Req 2: Schema, missingness, anomalies & quality audit
│   ├── 02_Data_Preparation.ipynb               # Req 3: Bilingual cleaning, taxonomy & feature engineering
│   ├── 03_Analytical_Methodology.ipynb         # Req 4: Chi-square, Cramér's V, Mann-Whitney & Kruskal-Wallis
│   └── 04_EDA_Visualization.ipynb              # Req 5: Executive EDA storytelling, charts 04–10 & dashboard
├── reports/
│   ├── GAHAR_Interactive_Dashboard.html        # Standalone offline interactive dashboard (Egypt map + filters + search)
│   ├── GAHAR_Visual_Report.md                  # Organized EDA visual report with KPI scorecard
│   ├── Executive_Summary.md                    # Stakeholder findings & prioritized recommendations (Req 6/7)
│   └── statistical_summary.json                # Verified Chi-square, validity & concentration metrics
├── src/
│   ├── fetch_data.py                           # Live GAHAR API extractor
│   ├── prepare_data.py                         # Reproducible cleaning & feature engineering module
│   ├── analytics_pipeline.py                   # Statistical tests & 10-chart 300-DPI generator
│   └── build_dashboard.py                      # Offline Plotly HTML executive dashboard compiler
├── visualizations/
│   ├── 01_missing_values_diagnostic.png        # Req 2: Raw missingness & zero-variance schema audit
│   ├── 02_status_vs_active_consistency.png     # Req 2: 61 expired/unspecified active contradictions
│   ├── 03_governorate_and_sector_coverage.png  # Req 2: Initial governorate & sector volume profile
│   ├── 04_accreditation_funnel_and_entity_paradox.png   # Req 5: National funnel & EHA vs. MOH paradox
│   ├── 05_governorate_coverage_and_uhis_equity.png      # Req 5: 27-gov concentration curve & regional gap
│   ├── 06_facility_category_outcomes_matrix.png         # Req 5: Category outcomes & Lab/Radiology risk
│   ├── 07_registration_growth_and_uhis_expansion.png    # Req 5: 2019–2026 expansion & private surge
│   ├── 08_reaccreditation_pipeline_2026_2029.png        # Req 5: Quarterly 2027 tsunami & 142 overdue backlog
│   ├── 09_validity_cycles_and_standards_editions.png    # Req 5: 3-yr vs. 1-yr cycles & 2025 standards edition
│   └── 10_gov_category_heatmap_and_risk_map.png         # Req 5: Governorate × category specialization matrix
├── .gitignore
├── README.md
└── requirements.txt
```
