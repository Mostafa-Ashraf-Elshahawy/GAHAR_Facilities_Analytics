# GAHAR Healthcare Facilities Accreditation — EDA & Visual Analytics Report

**Author:** Kareem Alaa (`692300273` — Member 4, Requirement 5: EDA & Visualization [15%])  
**Data Source:** General Authority for Healthcare Accreditation and Regulation (GAHAR), Egypt (`n = 1,144` facilities, 27 governorates, snapshot Dec 7, 2026)  
**Interactive Deliverable:** Open [GAHAR_Interactive_Dashboard.html](./GAHAR_Interactive_Dashboard.html) directly in any web browser for live multi-dimensional cross-filtering, interactive Egypt 27-governorate map click-to-drill, 2027 quarterly renewal drill-down, Arabic/English facility search, and CSV export.

---

## 1. Executive KPI Scorecard

| Evaluation Dimension | Key Performance Indicator (KPI) | Measured Value | Key Takeaway |
| :--- | :--- | :--- | :--- |
| **National Accreditation Funnel** | Accredited Facilities (Full + Conditional) | **1,004 / 1,144 (87.8%)** | `632` Full (`55.2%`) + `372` Conditional (`32.5%`) |
| **Adverse Outcomes** | Refused / Suspended + Expired / Cancelled | **122 / 1,144 (10.7%)** | `79` Refused/Suspended (`6.9%`) + `43` Expired/Cancelled (`3.8%`) |
| **Entity Paradox (`sectorAr`)** | EHA vs. MOH Full Accreditation Rate | **85.4% vs. 1.8%** | MOH holds `91.2%` Conditional (`259/284`); EHA holds `85.4%` Full (`268/314`) |
| **Geographic Equity** | UHIS Phase 1 (6 Govs) Share & Full Rate | **48.4% volume / 79.6% Full** | Top 10 govs = `73.4%`; Bottom 10 govs = `11.3%` (`129` facilities) |
| **Compliance Risk Hotspots** | Highest Adverse Category Rates | **Labs 39.4% · Radiology 28.6%** | `0%` Conditional outside Primary Care & Hospitals (binary pass/fail) |
| **Growth Trajectory** | Registration Scale-Up (2019 → 2026) | **31 → 362 (11.7× growth)** | Non-UHIS flipped to `68.4%` in 2025–26; Private surged `+168%` in 2026 |
| **Operational Bottleneck** | 2027 Renewal Surge & Overdue Backlog | **492 due in 2027 · 142 overdue** | Peak `166` renewals in `2027Q2` (`3.5×` steady-state quarterly load) |
| **Registry Integrity** | Active Mismatches & Date Inversions | **61 mismatches · 38 inversions** | `47/61` (`77.0%`) status/active contradictions occur in Private Sector |

---

## 2. Accreditation Funnel & The "Curative" Entity Paradox (Q1 & Q3)

![Accreditation Funnel and Entity Paradox](../visualizations/04_accreditation_funnel_and_entity_paradox.png)

- **Why Granular Entity Disaggregation Matters:** Grouping `هيئة الرعاية الصحية` (EHA) and `وزارة الصحة` (MOH) inside raw `sector = curative` produces a misleading blended `45.6%` Full Accreditation rate. Separating by `sectorAr` uncovers a dramatic **83.6-percentage-point gulf**: **EHA (`n=314`) reaches `85.4%` Full Accreditation** (`2.5%` adverse), whereas **MOH (`n=284`) sits at `1.8%` Full and `91.2%` Conditional**.
- **Private Sector Duality (`n=425`):** Achieves a strong `70.8%` Full Accreditation rate, yet simultaneously accounts for the largest absolute share of adverse outcomes (`81` facilities = `19.1%`) and `77.0%` of all registry `isActive` mismatches (`47/61`).

---

## 3. Geographic Equity & UHIS Phase 1 Readiness (Q2)

![Governorate Coverage and UHIS Equity](../visualizations/05_governorate_coverage_and_uhis_equity.png)

- **Extreme Spatial Concentration:** All 6 **UHIS Phase 1 governorates** (`Ismailia: 151`, `Aswan: 125`, `Port Said: 82`, `Luxor: 81`, `Suez: 73`, `South Sinai: 42`) sit inside Egypt's Top 10 and collectively capture **`48.4%` (`554/1,144`)** of the national registry (`χ² = 318.0`, Cramér's `V = 0.531`, `p = 1.27e-68`).
- **Two-Tier Quality Gap:** UHIS Phase 1 attains **`79.6%` Full Accreditation** (`8.1%` Conditional), Greater Cairo (`n=186`) sits at **`46.2%` Full / `39.8%` Conditional**, while the remaining 18 governorates (`n=403`) sit at **`26.1%` Full / `62.8%` Conditional**. Border governorates remain sparsely covered (`Red Sea: 3`, `New Valley: 4`, `Matrouh: 6`, `North Sinai: 6`).

---

## 4. Facility Category Outcomes & Diagnostic Risk Hotspots (Q1)

![Facility Category Outcomes Matrix](../visualizations/06_facility_category_outcomes_matrix.png)

- **Structural Policy Rule:** **Only `Primary Care Units` (`50.5%` Conditional) and `Hospitals` (`44.6%` Conditional) receive Conditional Accreditation.** Every other facility type (`Pharmacies`, `Day Surgery`, `Laboratories`, `Private Clinics`, `Radiology`, `Physical Therapy`, `Convalescence`) exhibits **`0.0%` Conditional Accreditation** (`χ² = 403.8`, Cramér's `V = 0.346`, `p = 1.25e-70`).
- **Diagnostic Vulnerability:** **Laboratories (`39.4%` adverse: `16` refused, `12` expired out of `71`)** and **Radiology Centers (`28.6%` adverse: `10/35`)** face the highest compliance barriers nationwide.

---

## 5. Registration Growth (2019–2026) & 2027 Renewal Tsunami (Q4)

![Registration Growth and UHIS Expansion](../visualizations/07_registration_growth_and_uhis_expansion.png)

![Re-Accreditation Pipeline 2026-2029](../visualizations/08_reaccreditation_pipeline_2026_2029.png)

- **The Geographic & Private Expansion Pivot:** Annual registrations scaled **11.7×** from `31` (2019) to `362` (2026). While `89.4%` of 2019–2021 entries occurred in UHIS Phase 1, **`68.4%` of 2025–2026 entries (`436/637`) occurred in non-UHIS governorates**, accompanied by a **`+168%` private-sector surge in 2026 (`68 → 182`)** matching public entries (`180`).
- **Acute 2027 Q1–Q3 Audit Bottleneck:** Exactly **`492` facilities** are scheduled for re-accreditation in 2027—peaking at **`166` in `2027Q2`** (`111` Conditional + `55` Full) and **`420` across Q1–Q3 2027**, roughly **3.5×** the `2028–2029` steady-state pace (`37–57/quarter`). Additionally, **`142` currently accredited facilities** (`87` Conditional + `55` Full) already show past-due renewal dates (`< 2026-12-07`).

---

## 6. Validity Cycles, Standards Editions & Regional Ecosystem Mix

![Validity Cycles and Standards Editions](../visualizations/09_validity_cycles_and_standards_editions.png)

![Governorate Category Heatmap](../visualizations/10_gov_category_heatmap_and_risk_map.png)

- **3-Year vs. 1-Year Cycle Mechanics:** Full Accreditation carries a median validity of **`1,095 days` (3 years)** versus **`364 days` (1 year)** for Conditional Accreditation (Mann-Whitney `U = 229,655`, `p = 5.05e-154`). Meanwhile, `87.4%` of all Conditional Accreditations (`325/372`) sit under the **`2025` standards edition** (`χ² = 501.5`, `V = 0.386`).
- **Service Specialization & Local Gaps:** UHIS governorates (`Aswan: 72%`, `Luxor: 67%`, `South Sinai: 48%`) are heavily anchored by Primary Care units, whereas **Cairo (`51%` hospitals)** and **Alexandria (`31%` hospitals, `18%` day surgery)** act as tertiary/private hubs. Clear service gaps stand out (e.g., `0` accredited Radiology Centers in Aswan/South Sinai, `0` Pharmacies in Alexandria/Sharqia/Menoufia, `0` Laboratories in Minya).
