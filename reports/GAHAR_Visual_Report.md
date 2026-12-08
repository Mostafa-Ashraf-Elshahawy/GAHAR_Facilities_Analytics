# GAHAR Healthcare Facilities Accreditation — EDA & Visual Analytics Report

**Author:** Kareem Alaa (`692300273` — Member 4, Requirement 5: EDA & Visualization [15%])  
**Data Source:** General Authority for Healthcare Accreditation and Regulation (GAHAR), Egypt (`n = 1,144` facilities, 27 governorates, snapshot Dec 7, 2026)  
**Live Interactive Dashboard (Vercel):** **[https://gahar-facilities-dashboard.vercel.app](https://gahar-facilities-dashboard.vercel.app)** (instant public access, one-click **English / Arabic** switch, custom GAHAR emblem, Search & quick-pills, interactive 27-governorate Egypt Map, 2027 renewal drill-down, and CSV export; offline HTML copy also included at [GAHAR_Interactive_Dashboard.html](./GAHAR_Interactive_Dashboard.html)).

---

## 1. Executive KPI Scorecard

| Key Question | Headline KPI | Measured Value | Simple Takeaway |
| :--- | :--- | :--- | :--- |
| **1. Who gets accredited?** | Overall Accredited Rate | **87.8%** (`1,004 / 1,144`) | `55.2%` Full (`632`) + `32.5%` Conditional (`372`) · `10.7%` Adverse (`122`) |
| **1b. Entity Divide** | EHA vs. MOH Full Accreditation | **85.4% vs. 1.8%** | EHA leads with Full Accreditation (`268/314`), while MOH sits at `91.2%` Conditional (`259/284`) |
| **2. Where are they?** | UHIS Phase 1 (6 Govs) Share & Quality | **48.4% volume / 79.6% Full** | All 6 UHIS Phase 1 governorates rank in Egypt's Top 10; Bottom 10 govs = `11.3%` |
| **3. Which types struggle?** | Highest Adverse Categories | **Labs 39.4% · Radiology 28.6%** | Only Primary Care & Hospitals get Conditional (`0%` for all other types — strict pass/fail) |
| **4. When & what's next?** | Growth (2019→2026) & 2027 Wave | **11.7× growth · 492 in 2027** | Private jumped `+168%` in 2026; peak `166` renewals in `2027Q2` (`3.5×` normal) + `142` overdue |

---

## 2. Chart 1 — Who Achieves Full Accreditation? (National Mix & Top 6 Entities)

![Who Achieves Full Accreditation](../visualizations/04_accreditation_and_entity_paradox.png)

- **National Mix (`n = 1,144`):** `87.8%` of registered facilities hold active accreditation (`55.2%` Full + `32.5%` Conditional), while `10.7%` (`122`) have adverse outcomes (`79` Refused/Suspended + `43` Expired/Cancelled) and `1.6%` (`18`) are unspecified.
- **The EHA vs. MOH Quality Gap:** Separating the top 6 entities (covering `95.8%` of Egypt's registry) uncovers an **83.6-percentage-point divide** hidden inside raw `curative` records: **Egypt Healthcare Authority (EHA)** achieves **`85.4%` Full Accreditation**, whereas **Ministry of Health (MOH)** sits at **`91.2%` Conditional and `1.8%` Full**.
- **Private Sector (`n = 425`):** Reaches `70.8%` Full Accreditation, while accounting for `19.1%` adverse outcomes (`81` facilities) and `77.0%` (`47/61`) of registry status/active mismatches.

---

## 3. Chart 2 — Where Are Accredited Facilities? (Top 10 Governorates & Regional Gap)

![Geography and UHIS Readiness](../visualizations/05_geography_and_uhis_readiness.png)

- **UHIS Phase 1 Leadership:** All 6 **UHIS Phase 1 governorates** (`Ismailia: 151`, `Aswan: 125`, `Port Said: 82`, `Luxor: 81`, `Suez: 73`, `South Sinai: 42`) sit inside Egypt's Top 10 and capture **`48.4%` (`554/1,144`)** of the entire national registry.
- **Regional Quality Ladder:** Full Accreditation drops sharply across Egypt's three regional tiers: **`79.6%`** in UHIS Phase 1 → **`46.2%`** in Greater Cairo (`n = 186`) → **`26.1%`** across the remaining 18 governorates (`n = 403`), where `62.8%` remain Conditional. Border governorates remain sparse (`Red Sea: 3`, `New Valley: 4`).

---

## 4. Chart 3 — Which Facility Types Struggle Most? (Category Risk Hotspots)

![Facility Types and Risk Hotspots](../visualizations/06_facility_types_and_risk_hotspots.png)

- **Key Policy Rule:** **Only `Primary Care Units` (`50.5%` Conditional) and `Hospitals` (`44.6%` Conditional) receive Conditional Accreditation.** Every other facility type (`Pharmacies`, `Day Surgery`, `Laboratories`, `Private Clinics`, `Radiology`) has **`0.0%` Conditional Accreditation** (strict pass/fail).
- **High-Risk Diagnostic Hotspots:** **Laboratories (`39.4%` adverse: `28/71`)** and **Radiology Centers (`28.6%` adverse: `10/35`)** exhibit the highest refusal and expiration rates nationwide and need targeted pre-assessment readiness support.

---

## 5. Chart 4 — When Did Accreditation Grow & What's Coming in 2027?

![Growth and 2027 Renewal Wave](../visualizations/07_growth_and_2027_renewal_wave.png)

- **11.7× Registration Growth (`2019–2026`):** Annual registrations grew from `31` (2019) to `362` (2026). In `2025–2026`, `68.4%` of new entries came from non-UHIS governorates, and **Private Sector entries surged `+168%` in 2026 (`68 → 182`)**, matching public entries (`180`).
- **2027 Renewal Wave (`492` Facilities):** Because Full cycles run **3 years** (`1,095` days median) and Conditional cycles run **1 year** (`364` days median), **`492` accredited facilities** come due in 2027 — peaking at **`166` in `2027Q2`** (`3.5×` the `2028–2029` steady-state pace), on top of **`142` already past-due renewals**.

---

## 6. Interactive Dashboard Guide (`GAHAR_Interactive_Dashboard.html`)

Built for effortless exploration by any non-technical user (zero server or internet needed):
1. **Top Bar & Bilingual Toggle:** Custom GAHAR Healthcare Shield emblem + one-click **`العربية / English`** switch + **Export CSV** + **Reset**.
2. **1-Row Quick Controls:** Live Arabic/English facility search, 27-governorate dropdown, and instant Sector (`EHA / MOH / Private / Other`) & Status (`Full / Conditional / Adverse`) pills.
3. **4 Clean Tabs:** **Overview** (interactive Donut, Top 6 Entities, clickable Facility Types), **Egypt Map** (click any governorate to open its spotlight card), **Growth & 2027** (click any quarter bar to inspect its renewal cohort), and **Facilities Directory** (sortable, paginated, CSV-exportable table).
