# Multicenter Hospital Operational Efficiency & Pabón Lasso Analysis (Part 3)

A reproducible Python pipeline evaluating **hospital bed utilization, Pabón Lasso operational efficiency quadrants, exact stay-interval monthly Bed Occupancy Rate (BOR) trends, Length of Stay (LOS) distributions, ICU bed-day shares, and economic efficiency** across **six tertiary hospitals** ($N = 41,000$ inpatient admissions; Jan 1 – Dec 31, 2026; 100% observed LOS).

---

## Study Highlights

- **Study Period:** 2026-01-01 to 2026-12-31 (365 days; 41,000 admissions; 37,934 completed discharges within the study window)
- **Pabón Lasso Quadrant Boundaries (Unweighted Six-Hospital Mean):**
  - **Mean BOR:** **66.94%**
  - **Mean BTR:** **8.41 discharges/bed/year**
- **Quadrant III (Optimal Efficiency — High BOR / High BTR):** Both 1,000-bed hospitals (**Apex Tertiary**, **National Specialist & Trauma**) and both 700-bed hospitals (**Beacon Regional**, **Harborview Teaching**), achieving BOR **68.7%–71.3%**, BTR **8.59–9.29**, and Bed Turnover Intervals (BTI) of **11.3–13.3 days**
- **Quadrant I (Low Utilisation — Low BOR / Low BTR):** Both 500-bed hospitals (**Crestwood Medical**, **Valley General**), with BOR **60.3%–61.0%**, BTR **7.32–7.37**, and longer BTI (**19.5–19.7 days**)
- **Department Resource Intensity:** **Nephrology & Critical Care** drives the highest unit cost (**$883/occupied bed-day**, 54.8% ICU admission rate), followed by **Surgery & Trauma** (**$650/bed-day**, 24.8% ICU rate)

---

## Table 1. Annual Hospital Efficiency & Pabón Lasso Classification

| Hospital | Tier | Active Beds | Admissions | Completed Discharges | Occupied Bed-Days | BOR (%) | BTR (disch/bed/yr) | ALOS (days) | BTI (days) | Pabón Lasso Quadrant |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **National Specialist & Trauma Hospital** | Tertiary-1000 | 1,000 | 10,000 | 9,285 | 260,204 | **71.29%** | **9.29** | 25.40 | 11.29 | **III — High Efficiency (Optimal)** |
| **Apex Tertiary Medical Center** | Tertiary-1000 | 1,000 | 10,000 | 9,260 | 260,130 | **71.27%** | **9.26** | 25.40 | 11.33 | **III — High Efficiency (Optimal)** |
| **Beacon Regional Referral Hospital** | Tertiary-700 | 700 | 6,500 | 6,013 | 176,626 | **69.13%** | **8.59** | 26.55 | 13.12 | **III — High Efficiency (Optimal)** |
| **Harborview Teaching Hospital** | Tertiary-700 | 700 | 6,500 | 6,031 | 175,454 | **68.67%** | **8.62** | 26.53 | 13.27 | **III — High Efficiency (Optimal)** |
| **Crestwood Medical & Surgical Center** | Tertiary-500 | 500 | 4,000 | 3,658 | 111,329 | 61.00% | 7.32 | 27.42 | 19.46 | **I — Low Utilisation** |
| **Valley General & Specialty Hospital** | Tertiary-500 | 500 | 4,000 | 3,687 | 109,994 | 60.27% | 7.37 | 27.08 | 19.67 | **I — Low Utilisation** |

---

## Table 2. Economic & ICU Bed-Day Efficiency by Hospital

| Hospital | Tier | Occupied Bed-Days | Cost / Bed-Day (USD) | Cost / Completed Discharge (USD) | ICU Bed-Day Share (%) | 30-Day Readmission (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Apex Tertiary Medical Center** | Tertiary-1000 | 260,130 | $614.71 | $15,365.99 | 20.65% | 11.08% |
| **National Specialist & Trauma Hospital** | Tertiary-1000 | 260,204 | $619.89 | $15,447.94 | 21.27% | 10.91% |
| **Beacon Regional Referral Hospital** | Tertiary-700 | 176,626 | $618.81 | $16,162.04 | 20.98% | 11.38% |
| **Harborview Teaching Hospital** | Tertiary-700 | 175,454 | $626.53 | $16,326.92 | 22.03% | 10.97% |
| **Crestwood Medical & Surgical Center** | Tertiary-500 | 111,329 | $627.16 | $16,863.57 | 21.52% | 11.68% |
| **Valley General & Specialty Hospital** | Tertiary-500 | 109,994 | $618.67 | $16,478.49 | 21.42% | 11.18% |

---

## Table 3. Department-Level Efficiency & Resource Intensity

| Department | Admissions | Occupied Bed-Days | Mean LOS (days) | Median LOS (days) | Prolonged LOS ≥16d (%) | ICU Rate (%) | Cost / Bed-Day (USD) | 30d Readmission (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Internal Medicine** | 13,202 | 349,957 | 26.94 | 23.0 | 68.8% | 14.4% | $567.85 | 10.9% |
| **Cardiology** | 8,186 | 219,092 | 27.28 | 23.0 | 69.7% | 14.2% | $568.19 | 11.1% |
| **Pulmonology** | 7,399 | 198,662 | 27.33 | 23.0 | 69.8% | 14.4% | $565.68 | 11.5% |
| **Surgery & Trauma** | 7,342 | 195,976 | 27.28 | 23.0 | 70.6% | 24.8% | **$649.51** | 11.4% |
| **Nephrology & Critical Care** | 4,871 | 130,050 | 27.42 | 23.0 | 70.0% | **54.8%** | **$883.35** | 10.9% |

---

## Table 4. Length of Stay Distribution (Completed Discharges)

| Hospital | Completed Discharges | Mean LOS (SD) | Median LOS (IQR) | LOS ≤7d (%) | LOS 8–15d (%) | Prolonged LOS ≥16d (%) | Extended LOS ≥30d (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Apex Tertiary Medical Center** | 9,260 | 25.4 (17.3) | 22.0 (13.0–33.0) | 9.8% | 22.7% | 67.5% | 31.5% |
| **National Specialist & Trauma Hospital** | 9,285 | 25.4 (17.7) | 21.0 (13.0–34.0) | 10.2% | 23.7% | 66.1% | 31.9% |
| **Beacon Regional Referral Hospital** | 6,013 | 26.6 (17.9) | 22.0 (13.0–35.0) | 8.9% | 22.0% | 69.1% | 35.0% |
| **Harborview Teaching Hospital** | 6,031 | 26.5 (18.1) | 22.0 (14.0–35.0) | 8.9% | 21.8% | 69.4% | 34.2% |
| **Crestwood Medical & Surgical Center** | 3,658 | 27.4 (19.0) | 23.0 (13.0–37.0) | 9.1% | 22.0% | 68.9% | 37.1% |
| **Valley General & Specialty Hospital** | 3,687 | 27.1 (18.5) | 22.0 (14.0–36.0) | 8.4% | 21.7% | 69.9% | 35.8% |

*Full 6-sheet formatted Excel workbook available in [`tables/Six_Hospital_Efficiency_Pabon_Lasso.xlsx`](tables/Six_Hospital_Efficiency_Pabon_Lasso.xlsx).*

---

## Publication Figures

### Enhanced Pabón Lasso Model with Constant ALOS Reference Lines
![Pabón Lasso Model with ALOS Lines] <img width="4050" height="2700" alt="Figure_3_Pabon_Lasso_With_ALOS_Lines" src="https://github.com/user-attachments/assets/095f72d0-3315-4521-91da-3090a0f98535" />



### Classic Pabón Lasso Operational Efficiency Quadrants
![Classic Pabón Lasso] <img width="3900" height="2550" alt="Figure_1_Pabon_Lasso" src="https://github.com/user-attachments/assets/e14e8d1c-0b54-45a8-a346-933391f80960" />


### Monthly Bed Occupancy Rate (BOR) Trends (Jan–Dec 2026)
![Monthly BOR Trends] <img width="4500" height="3750" alt="Figure_2_Monthly_BOR_Trends" src="https://github.com/user-attachments/assets/9f46b624-9af3-4d89-9c1a-57d58556a116" />


### Economic & Department Resource Utilization Efficiency
![Economic and Department Efficiency] <img width="4800" height="2040" alt="Figure_4_Economic_and_Department_Efficiency" src="https://github.com/user-attachments/assets/a4599162-c277-4ef6-a922-37f8d1ea3b9c" />


---

## Repository Structure

```text
six-hospital-efficiency-pabon-lasso/
├── data/
│   └── Master_Six_Hospital_WHO_ICD10_Dataset.csv
├── figures/
│   ├── Figure_1_Pabon_Lasso.png
│   ├── Figure_2_Monthly_BOR_Trends.png
│   ├── Figure_3_Pabon_Lasso_With_ALOS_Lines.png
│   └── Figure_4_Economic_and_Department_Efficiency.png
├── src/
│   └── hospital_efficiency_pabon_lasso.py
├── tables/
│   └── Six_Hospital_Efficiency_Pabon_Lasso.xlsx
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## Installation & Usage

```bash
git clone https://github.com/<your-username>/six-hospital-efficiency-pabon-lasso.git
cd six-hospital-efficiency-pabon-lasso
pip install -r requirements.txt
python src/hospital_efficiency_pabon_lasso.py
```

Custom paths:

```bash
python src/hospital_efficiency_pabon_lasso.py   --input data/Master_Six_Hospital_WHO_ICD10_Dataset.csv   --output outputs
```

## License

MIT License. See `LICENSE` for details.
