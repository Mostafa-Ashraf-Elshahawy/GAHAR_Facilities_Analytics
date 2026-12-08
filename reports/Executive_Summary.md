# Executive Summary — GAHAR Healthcare Facilities Accreditation & Coverage Analysis (Egypt)

**Prepared For:** GAHAR Regulators, Ministry of Health & Population (MOHP), UHIS Planners, and Private Healthcare Operators  
**Scope:** Complete public registry snapshot (`n = 1,144` facilities, 27 governorates, 2019–2029 cycles)

---

## Headline Findings

1. **High Overall Pass Volume, Sharp Hidden Entity Divide:** Although `87.8%` of registered facilities hold active accreditation (`55.2%` Full, `32.5%` Conditional), disaggregating the public curative sector reveals a stark gap: **Egypt Healthcare Authority (EHA)** facilities achieve **`85.4%` Full Accreditation** (`268/314`), whereas **Ministry of Health (MOH)** facilities sit at **`1.8%` Full / `91.2%` Conditional** (`259/284`).
2. **Geographic Concentration Is Shifting Rapidly Outside UHIS Phase 1:** The 6 UHIS Phase 1 governorates hold `48.4%` of cumulative volume (`554`) and `79.6%` Full Accreditation, while the bottom 10 governorates hold just `11.3%` (`129`). However, **`68.4%` of 2025–2026 registrations (`436/637`)** occurred in non-UHIS governorates and **private registrations jumped `+168%` in 2026 (`68 → 182`)**, signaling accelerating national adoption.
3. **Imminent 2027 Q1–Q3 Re-Accreditation Bottleneck:** Because 1-year Conditional cycles (`364d` median) from 2025–2026 MOH entries overlap with 3-year Full cycles (`1,095d` median) from 2024, GAHAR faces **`492` scheduled renewals in 2027** (peaking at **`166` in `2027Q2`**, `3.5×` the 2028–2029 baseline) on top of **`142` already past-due accredited records** as of Dec 7, 2026.
4. **Diagnostic Compliance Vulnerability:** Laboratories (`39.4%` adverse) and Radiology Centers (`28.6%` adverse) face the steepest failure rates because non-hospital/non-primary-care categories operate under binary pass/fail outcomes (`0%` Conditional).
5. **Actionable Registry Data-Governance Gaps:** `61` expired, cancelled, or status-missing facilities remain flagged `isActive = True` (`77%` in the Private Sector), `38` rows show inverted `lastCycleDate < registrationDate` timestamps, and 6 portal schema fields remain 100% unpopulated.

---

## Prioritized Recommendations

| Priority | Target Stakeholder | Actionable Recommendation | Quantified Impact / Target |
| :---: | :--- | :--- | :--- |
| **P1 (Immediate)** | GAHAR Audit & IT Governance | Automate `isActive` deactivation rules, resolve the `61` status contradictions & `38` date inversions, and triage the `142` past-due accredited renewals. | Raises registry integrity from `91.3%` to `100%` and clears overdue renewal backlog. |
| **P2 (Q1–Q3 2027)** | GAHAR Accreditation Operations | Surge survey-team capacity or stagger MOH Conditional-to-Full upgrade audits across `2027Q1–Q3` (`420` renewals; `166` in `2027Q2` alone). | Prevents 3.5× audit queue congestion during peak 2027 wave. |
| **P3 (Medium-Term)** | MOHP & UHIS Phase 2 Planners | Launch structured pre-accreditation readiness coaching for the `259` Conditional MOH units and target underserved border governorates (`Red Sea`, `New Valley`, `Matrouh`, `North Sinai`). | Accelerates conversion from 1-year Conditional to 3-year Full status before Phase 2 rollout. |
| **P4 (Medium-Term)** | GAHAR & Private Diagnostics | Introduce targeted pre-survey technical checklists or conditional remediation pathways for Laboratories (`39.4%` adverse) and Radiology Centers (`28.6%` adverse). | Reduces repeat refusals and expands private diagnostic capacity in zero-coverage governorates (e.g., Aswan Radiology, Minya Labs). |

---

## Key Limitations & Analytical Guardrails

- **Cross-Sectional Snapshot:** API timestamps (`publishedAt = 2026-12-07`) reflect a single registry snapshot; longitudinal facility-level transition paths (e.g., Conditional → Full conversion speed) cannot be measured without historical snapshots.
- **No Capacity / Population Denominators:** Each facility counts equally (`1 row = 1 facility`) regardless of bed count, patient throughput, or governorate population.
- **Correlation vs. Causation:** Strong Chi-square associations (`Cramér's V = 0.33–0.53`) identify structural policy and maturity differences across UHIS, entities, and categories rather than proving causal inspection failure mechanisms.
