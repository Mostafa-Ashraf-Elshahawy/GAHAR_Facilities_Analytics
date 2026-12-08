# GAHAR Healthcare Facilities Accreditation Analytics (Egypt)

A university Data Analytics team project (4 members) analyzing Egypt's accredited and registered healthcare facilities from the **General Authority for Healthcare Accreditation and Regulation (GAHAR)** public registry API.

## Team Members & Requirement Split
- **Mostafa Ashraf (`692300252`)** — Req 2: Data Understanding & Quality
- **Abdelrahman Amin (`692300282`)** — Req 1: Problem Definition & Req 6: Results & Interpretation
- **Yousef Abdellatif (`692330249`)** — Req 3: Data Preparation & Req 4: Analytical Methodology
- **Kareem Alaa (`692300273`)** — Req 5: EDA & Visualization
- **All 4 Members** — Req 7: Communication / Storytelling & Req 8: Reproducibility / Documentation

---

## Dataset Source & Refresh

- **Source:** General Authority for Healthcare Accreditation and Regulation (GAHAR), Egypt
- **API Endpoint:** `https://admin.gahar.gov.eg/api/Facilities?page=1&pageSize=2000`
- **Snapshot Size:** 1,144 facilities, 24 raw fields (covering all 27 Egyptian governorates, registration dates 2019–2026, and re-accreditation schedules through 2029)

To refresh the raw JSON and CSV snapshots from the live API:

```bash
pip install -r requirements.txt
python src/fetch_data.py
```

---

## Folder Structure

```text
├── data/
│   ├── raw/
│   │   ├── gahar_facilities_raw.json
│   │   └── gahar_facilities_raw.csv
│   └── processed/
│       └── gahar_facilities_clean.csv
├── documentation/
│   ├── Project_Documentation.docx
│   ├── Team_Task_Distribution.pdf
│   └── references/
│       └── Data Analytics Project Requirements.pdf
├── notebooks/
│   ├── 01_Data_Understanding.ipynb
│   ├── 02_Data_Preparation.ipynb
│   ├── 03_Analytical_Methodology.ipynb
│   └── 04_EDA_Visualization.ipynb
├── reports/
├── src/
│   └── fetch_data.py
├── visualizations/
│   ├── 01_missing_values_diagnostic.png
│   ├── 02_status_vs_active_consistency.png
│   ├── 03_governorate_and_sector_coverage.png
│   ├── 04_accreditation_tier_by_sector.png
│   ├── 05_top_governorates_uhis_highlight.png
│   └── 06_reaccreditation_pipeline_2025_2029.png
├── .gitignore
├── README.md
└── requirements.txt
```
