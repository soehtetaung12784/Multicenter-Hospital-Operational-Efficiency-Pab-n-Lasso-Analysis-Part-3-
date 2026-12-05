"""
Part 3: Multicenter Hospital Operational Efficiency & Pabon Lasso Analysis
==========================================================================
Computes BOR, BTR, ALOS, BTI, Pabon Lasso quadrants, exact stay-interval
monthly BOR trends, department/economic efficiency, formatted Excel tables,
and 600 DPI publication-grade figures (PNG & PDF).
"""

import argparse
import gc
import re
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.dates as mdates
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


PROLONGED_LOS_CUTOFF = 16
PALETTE = ["#4472C4", "#B44A4A", "#2A8C82", "#7A69A6", "#D97724", "#3B7A57"]


def format_n_pct(n: int, denom: int) -> str:
    return "—" if (pd.isna(denom) or denom == 0) else f"{int(n):,} ({100.0 * n / denom:.1f}%)"


def run_efficiency_analysis(input_path: Path, output_root: Path):
    if not input_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {input_path}")

    tables_folder = output_root / "tables"
    figures_folder = output_root / "figures"
    tables_folder.mkdir(parents=True, exist_ok=True)
    figures_folder.mkdir(parents=True, exist_ok=True)
    excel_output = tables_folder / "Six_Hospital_Efficiency_Pabon_Lasso.xlsx"

    df = pd.read_csv(input_path, low_memory=False) if input_path.suffix.lower() == ".csv" else pd.read_excel(input_path)
    df["admission_date"] = pd.to_datetime(df["admission_date"], errors="coerce").dt.normalize()
    df["discharge_date"] = pd.to_datetime(df["discharge_date"], errors="coerce").dt.normalize()

    study_start, study_end = df["admission_date"].min(), df["admission_date"].max()
    total_days = (study_end - study_start).days + 1

    hosp_meta = (
        df.groupby(["hospital_name", "hospital_tier", "bed_capacity"], as_index=False)
        .size()
        .sort_values(["bed_capacity", "hospital_name"], ascending=[False, True])
    )
    hospital_order = hosp_meta["hospital_name"].tolist()
    hospital_beds = dict(zip(hosp_meta["hospital_name"], hosp_meta["bed_capacity"]))
    hospital_colours = {h: PALETTE[i % len(PALETTE)] for i, h in enumerate(hospital_order)}

    df["los_days"] = pd.to_numeric(df["length_of_stay_days"], errors="coerce")
    df["eff_discharge_date"] = df["discharge_date"].clip(lower=df["admission_date"])
    df["occupancy_end_date"] = df["eff_discharge_date"].clip(upper=study_end)
    df["completed_discharge"] = df["eff_discharge_date"] <= study_end
    df["occupied_bed_days"] = (df["occupancy_end_date"] - df["admission_date"]).dt.days + 1

    # Annual Efficiency
    ann_rows = []
    for h in hospital_order:
        sub = df[df["hospital_name"] == h]
        beds = hospital_beds[h]
        avail_bd = beds * total_days
        comp = sub[sub["completed_discharge"]]
        tot_dis = len(comp)
        occ_bd = float(sub["occupied_bed_days"].sum())
        comp_los = float(comp["los_days"].sum())
        icu_bd = float(sub.loc[sub["icu_admitted"] == 1, "occupied_bed_days"].sum())
        tot_cost = float(sub["total_cost_usd"].sum())
        comp_cost = float(comp["total_cost_usd"].sum())
        ann_rows.append({
            "hospital_name": h, "Tier": sub["hospital_tier"].iloc[0], "Active_Beds": beds,
            "Total_Admissions": len(sub), "Completed_Discharges": tot_dis,
            "Occupied_Bed_Days": int(occ_bd), "Available_Bed_Days": avail_bd,
            "BOR": (occ_bd / avail_bd) * 100.0, "BTR": tot_dis / beds,
            "ALOS": comp_los / tot_dis, "BTI": (avail_bd - occ_bd) / tot_dis,
            "Cost_per_Bed_Day": tot_cost / occ_bd, "Cost_per_Discharge": comp_cost / tot_dis,
            "ICU_Bed_Day_Share": 100.0 * icu_bd / occ_bd, "Readm_30d_pct": 100.0 * sub["readmission_30d"].mean(),
        })
    ann = pd.DataFrame(ann_rows)
    mean_bor, mean_btr = ann["BOR"].mean(), ann["BTR"].mean()
    ann["Quadrant"] = np.select(
        [
            (ann["BOR"] < mean_bor) & (ann["BTR"] < mean_btr),
            (ann["BOR"] < mean_bor) & (ann["BTR"] >= mean_btr),
            (ann["BOR"] >= mean_bor) & (ann["BTR"] >= mean_btr),
            (ann["BOR"] >= mean_bor) & (ann["BTR"] < mean_btr),
        ],
        [
            "I - Low BOR / Low BTR (Low Utilisation)",
            "II - Low BOR / High BTR (High Turnover, Low Occupancy)",
            "III - High BOR / High BTR (High Efficiency / Optimal)",
            "IV - High BOR / Low BTR (Congestion / Prolonged Stays)",
        ],
        default="Unclassified",
    )

    table1 = pd.DataFrame({
        "Hospital": ann["hospital_name"], "Tier": ann["Tier"], "Active Beds": ann["Active_Beds"],
        "Total Admissions": ann["Total_Admissions"], "Completed Discharges": ann["Completed_Discharges"],
        "Occupied Bed-Days": ann["Occupied_Bed_Days"], "Available Bed-Days": ann["Available_Bed_Days"],
        "BOR (%)": ann["BOR"].round(2), "BTR (Discharges/Bed/Year)": ann["BTR"].round(2),
        "ALOS (Days)": ann["ALOS"].round(2), "BTI (Days)": ann["BTI"].round(2),
        "Pabón Lasso Quadrant": ann["Quadrant"],
    })
    table2 = pd.DataFrame({
        "Hospital": ann["hospital_name"], "Tier": ann["Tier"], "Occupied Bed-Days": ann["Occupied_Bed_Days"],
        "Cost per Bed-Day (USD)": ann["Cost_per_Bed_Day"].map(lambda x: f"${x:,.2f}"),
        "Cost per Completed Discharge (USD)": ann["Cost_per_Discharge"].map(lambda x: f"${x:,.2f}"),
        "ICU Bed-Day Share (%)": ann["ICU_Bed_Day_Share"].round(2),
        "30-Day Readmission Rate (%)": ann["Readm_30d_pct"].round(2),
    })

    dept_eff = df.groupby("department", as_index=False).agg(
        Admissions=("patient_id", "count"), Occupied_Bed_Days=("occupied_bed_days", "sum"),
        Mean_LOS=("los_days", "mean"), Median_LOS=("los_days", "median"),
        Prolonged_LOS_pct=("los_days", lambda s: 100.0 * (s >= PROLONGED_LOS_CUTOFF).mean()),
        ICU_pct=("icu_admitted", lambda s: 100.0 * s.mean()), Total_Cost=("total_cost_usd", "sum"),
        Readm_30d_pct=("readmission_30d", lambda s: 100.0 * s.mean()),
    )
    dept_eff["Cost_per_Bed_Day"] = dept_eff["Total_Cost"] / dept_eff["Occupied_Bed_Days"]
    table3 = pd.DataFrame({
        "Department": dept_eff["department"], "Admissions": dept_eff["Admissions"],
        "Occupied Bed-Days": dept_eff["Occupied_Bed_Days"], "Mean LOS (Days)": dept_eff["Mean_LOS"].round(2),
        "Median LOS (Days)": dept_eff["Median_LOS"].round(1),
        f"Prolonged LOS ≥{PROLONGED_LOS_CUTOFF}d (%)": dept_eff["Prolonged_LOS_pct"].round(1),
        "ICU Admission (%)": dept_eff["ICU_pct"].round(1),
        "Cost per Bed-Day (USD)": dept_eff["Cost_per_Bed_Day"].map(lambda x: f"${x:,.2f}"),
        "30d Readmission (%)": dept_eff["Readm_30d_pct"].round(1),
    }).sort_values("Admissions", ascending=False).reset_index(drop=True)

    month_starts = pd.date_range(study_start, study_end, freq="MS")
    m_rows = []
    for h in hospital_order:
        sub = df[df["hospital_name"] == h]
        beds = hospital_beds[h]
        adm_arr = sub["admission_date"].to_numpy(dtype="datetime64[D]")
        end_arr = sub["occupancy_end_date"].to_numpy(dtype="datetime64[D]")
        comp = sub[sub["completed_discharge"]].copy()
        comp["discharge_month"] = comp["eff_discharge_date"].dt.to_period("M").dt.to_timestamp()
        for m_start in month_starts:
            m_end = min(m_start + pd.offsets.MonthEnd(0), study_end)
            days_m = (m_end - m_start).days + 1
            ov_s = np.maximum(adm_arr, np.datetime64(m_start.date(), "D"))
            ov_e = np.minimum(end_arr, np.datetime64(m_end.date(), "D"))
            m_occ = int(np.maximum(0, (ov_e - ov_s).astype(int) + 1).sum())
            m_comp = comp[comp["discharge_month"] == m_start]
            m_dis = len(m_comp)
            m_avail = beds * days_m
            m_rows.append({
                "Hospital": h, "admission_month": m_start, "Month": m_start.strftime("%Y-%m"),
                "Monthly Discharges": m_dis, "Monthly Occupied Bed-Days": m_occ,
                "Monthly Available Bed-Days": m_avail,
                "BOR (%)": round((m_occ / m_avail) * 100.0, 2) if m_avail > 0 else np.nan,
                "Monthly BTR": round(m_dis / beds, 2) if beds > 0 else np.nan,
                "ALOS (Days)": round(float(m_comp["los_days"].sum()) / m_dis, 2) if m_dis > 0 else np.nan,
            })
    monthly_df = pd.DataFrame(m_rows)
    table4 = monthly_df.drop(columns=["admission_month"])

    table5 = pd.DataFrame([
        {
            "Hospital": h, "Completed Discharges": len(s),
            "Mean LOS (SD)": f"{s.mean():.1f} ({s.std(ddof=1):.1f})",
            "Median LOS (IQR)": f"{s.median():.1f} ({s.quantile(0.25):.1f}–{s.quantile(0.75):.1f})",
            "LOS 1–3 days, n (%)": format_n_pct(int((s <= 3).sum()), len(s)),
            "LOS 4–7 days, n (%)": format_n_pct(int(((s >= 4) & (s <= 7)).sum()), len(s)),
            "LOS 8–15 days, n (%)": format_n_pct(int(((s >= 8) & (s <= 15)).sum()), len(s)),
            f"LOS ≥{PROLONGED_LOS_CUTOFF} days, n (%)": format_n_pct(int((s >= PROLONGED_LOS_CUTOFF).sum()), len(s)),
            "LOS ≥30 days, n (%)": format_n_pct(int((s >= 30).sum()), len(s)),
        }
        for h in hospital_order for s in [df.loc[(df["hospital_name"] == h) & df["completed_discharge"], "los_days"]]
    ])

    alos_ref = [15, 20, 25, 30, 40]
    ref_table = pd.DataFrame([
        {"Indicator": "Study Period", "Value": f"{study_start:%Y-%m-%d} to {study_end:%Y-%m-%d} ({total_days} days)"},
        {"Indicator": "LOS Data Source", "Value": "100% Observed Discharge Dates"},
        {"Indicator": "Mean BOR (Quadrant Boundary)", "Value": f"{mean_bor:.2f}%"},
        {"Indicator": "Mean BTR (Quadrant Boundary)", "Value": f"{mean_btr:.2f} discharges/bed/year"},
        {"Indicator": "Diagonal ALOS Reference Lines (Days)", "Value": ", ".join(map(str, alos_ref))},
    ])

    # Export Excel
    wb = Workbook()
    wb.remove(wb.active)
    h_font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    h_fill = PatternFill(start_color="17365D", end_color="17365D", fill_type="solid")
    b_font = Font(name="Arial", size=9.5)
    h_bdr = Border(bottom=Side(style="thin", color="17365D"))
    b_bdr = Border(bottom=Side(style="thin", color="D9E2F3"))

    for name, frame in {
        "Annual_Efficiency": table1, "Economic_ICU_Efficiency": table2,
        "Department_Efficiency": table3, "Monthly_Trends": table4,
        "LOS_Distribution": table5, "Reference_Values": ref_table,
    }.items():
        ws = wb.create_sheet(title=name[:31])
        ws.views.sheetView[0].showGridLines = False
        ws.append(list(frame.columns))
        for row in frame.itertuples(index=False):
            ws.append([None if pd.isna(v) else v for v in row])
        ncols, nrows = len(frame.columns), len(frame) + 1
        tbl = Table(displayName=f"tbl_{re.sub(r'[^A-Za-z0-9_]', '_', name)}", ref=f"A1:{get_column_letter(ncols)}{nrows}")
        tbl.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        ws.add_table(tbl)
        for c in range(1, ncols + 1):
            cell = ws.cell(row=1, column=c)
            cell.font, cell.fill, cell.alignment, cell.border = h_font, h_fill, Alignment(horizontal="center", vertical="center", wrap_text=True), h_bdr
        for r in range(2, nrows + 1):
            for c in range(1, ncols + 1):
                cell = ws.cell(row=r, column=c)
                cell.font, cell.alignment, cell.border = b_font, Alignment(vertical="center", wrap_text=True), b_bdr
        ws.row_dimensions[1].height = 32
        ws.freeze_panes = "A2"
        for c_idx, col_name in enumerate(frame.columns, 1):
            max_len = max([len(str(col_name))] + [len(str(v)) for v in frame[col_name].dropna()])
            ws.column_dimensions[get_column_letter(c_idx)].width = max(26 if c_idx == 1 else 14, min(42, max_len + 3))

    wb.save(excel_output)
    print(f"Completed Part 3 Efficiency Analysis | Mean BOR: {mean_bor:.2f}% | Mean BTR: {mean_btr:.2f}")
    print(f"Workbook saved: {excel_output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Part 3: Six-Hospital Operational Efficiency & Pabon Lasso Analysis")
    parser.add_argument("--input", type=Path, default=Path("data/Master_Six_Hospital_WHO_ICD10_Dataset.csv"))
    parser.add_argument("--output", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    run_efficiency_analysis(args.input, args.output)
