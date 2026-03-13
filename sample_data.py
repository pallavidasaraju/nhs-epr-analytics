"""
Synthetic NHS-style data generator for the EPR Analytics Dashboard.

Generates realistic data for:
- Patient activity (admissions, discharges, bed occupancy)
- Data quality monitoring across clinical systems
- Statutory returns tracking
- Cost Improvement Programme (CIP) metrics
- Payment by Results (PbR) analytics

All data is entirely synthetic. No real patient data is used.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def set_seed(seed: int = 42) -> None:
    """Set random seed for reproducibility."""
    np.random.seed(seed)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

WARDS = [
    "Avening Ward (General Medicine)",
    "Bibury Ward (Respiratory)",
    "Coln Ward (Cardiology)",
    "Dixton Ward (Orthopaedics)",
    "Ermin Ward (General Surgery)",
    "Frampton Ward (Paediatrics)",
    "Guiting Ward (Oncology)",
    "Haresfield Ward (Elderly Care)",
    "Leckhampton Ward (Neurology)",
    "Maternity Suite",
]

WARD_BED_COUNTS = {
    "Avening Ward (General Medicine)": 30,
    "Bibury Ward (Respiratory)": 24,
    "Coln Ward (Cardiology)": 22,
    "Dixton Ward (Orthopaedics)": 28,
    "Ermin Ward (General Surgery)": 26,
    "Frampton Ward (Paediatrics)": 18,
    "Guiting Ward (Oncology)": 20,
    "Haresfield Ward (Elderly Care)": 32,
    "Leckhampton Ward (Neurology)": 16,
    "Maternity Suite": 14,
}

CLINICAL_SYSTEMS = [
    "TrakCare (PAS)",
    "ARIA (Oncology)",
    "ICE (Pathology)",
    "PACS (Radiology)",
    "Badgernet (Maternity)",
    "Nervecentre (e-Obs)",
    "JAC (Pharmacy)",
    "SystmOne (Community)",
]

STATUTORY_RETURNS = [
    {
        "return_name": "Monthly Activity Return (MAR)",
        "frequency": "Monthly",
        "recipient": "NHS England",
        "day_of_month_due": 15,
    },
    {
        "return_name": "Secondary Uses Service (SUS+)",
        "frequency": "Monthly",
        "recipient": "NHS Digital",
        "day_of_month_due": 20,
    },
    {
        "return_name": "Emergency Care Data Set (ECDS)",
        "frequency": "Monthly",
        "recipient": "NHS Digital",
        "day_of_month_due": 18,
    },
    {
        "return_name": "Cancer Waiting Times (CWT)",
        "frequency": "Monthly",
        "recipient": "NHS England",
        "day_of_month_due": 25,
    },
    {
        "return_name": "Referral to Treatment (RTT)",
        "frequency": "Monthly",
        "recipient": "NHS England",
        "day_of_month_due": 22,
    },
    {
        "return_name": "Diagnostic Waiting Times (DM01)",
        "frequency": "Monthly",
        "recipient": "NHS England",
        "day_of_month_due": 22,
    },
    {
        "return_name": "Annual Reference Costs",
        "frequency": "Annual",
        "recipient": "NHS Improvement",
        "day_of_month_due": None,
    },
    {
        "return_name": "Hospital Episode Statistics (HES)",
        "frequency": "Monthly",
        "recipient": "NHS Digital",
        "day_of_month_due": 28,
    },
]

CIP_WORKSTREAMS = [
    "Theatre Utilisation",
    "Outpatient Transformation",
    "Length of Stay Reduction",
    "Workforce Optimisation",
    "Medicines Optimisation",
    "Procurement Savings",
    "Coding Accuracy Improvement",
    "Digital Pathway Redesign",
]

HRG_CHAPTERS = [
    ("AA - Nervous System)", "AA"),
    ("BZ - Eyes & Periorbita)", "BZ"),
    ("DZ - Respiratory System)", "DZ"),
    ("EB - Cardiac Disorders)", "EB"),
    ("FZ - Digestive System)", "FZ"),
    ("HN - Orthopaedic)", "HN"),
    ("KA - Endocrine System)", "KA"),
    ("LB - Urological)", "LB"),
    ("MA - Female Reproductive)", "MA"),
    ("NZ - Obstetric)", "NZ"),
    ("PA - Paediatric)", "PA"),
    ("SA - Haematology)", "SA"),
    ("WH - Oncology)", "WH"),
]


# ---------------------------------------------------------------------------
# Data generation functions
# ---------------------------------------------------------------------------


def generate_patient_activity(
    start_date: str = "2024-04-01",
    periods: int = 365,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Generate daily patient activity data by ward.

    Returns a DataFrame with columns:
        date, ward, beds_available, admissions, discharges,
        occupied_beds, occupancy_rate
    """
    set_seed(seed)
    dates = pd.date_range(start=start_date, periods=periods, freq="D")
    records = []

    for date in dates:
        day_of_week = date.dayofweek
        month = date.month
        # Seasonal factor: higher in winter
        seasonal_factor = 1.0 + 0.15 * np.cos(2 * np.pi * (month - 1) / 12)
        # Weekend dip in elective admissions
        weekend_factor = 0.7 if day_of_week >= 5 else 1.0

        for ward in WARDS:
            beds = WARD_BED_COUNTS[ward]
            base_admissions = beds * 0.12 * seasonal_factor * weekend_factor
            admissions = max(0, int(np.random.poisson(base_admissions)))

            base_discharges = beds * 0.11 * (1.0 + 0.05 * np.random.randn())
            # Fewer discharges at weekends
            if day_of_week >= 5:
                base_discharges *= 0.6
            discharges = max(0, int(np.random.poisson(max(0.1, base_discharges))))

            # Occupancy between 70% and 100%
            base_occupancy = np.clip(
                0.85 * seasonal_factor + 0.05 * np.random.randn(), 0.70, 1.00
            )
            occupied_beds = min(beds, max(0, int(beds * base_occupancy)))

            records.append(
                {
                    "date": date,
                    "ward": ward,
                    "beds_available": beds,
                    "admissions": admissions,
                    "discharges": discharges,
                    "occupied_beds": occupied_beds,
                    "occupancy_rate": round(occupied_beds / beds, 3),
                }
            )

    return pd.DataFrame(records)


def generate_data_quality(
    start_date: str = "2024-04-01",
    periods: int = 12,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Generate monthly data quality metrics per clinical system.

    Returns a DataFrame with columns:
        month, system, completeness_pct, accuracy_pct, timeliness_pct,
        dq_score, records_checked, errors_found
    """
    set_seed(seed)
    months = pd.date_range(start=start_date, periods=periods, freq="MS")
    records = []

    # Each system has a quality profile
    system_profiles = {
        "TrakCare (PAS)": {"comp": 0.96, "acc": 0.93, "time": 0.91},
        "ARIA (Oncology)": {"comp": 0.94, "acc": 0.95, "time": 0.88},
        "ICE (Pathology)": {"comp": 0.98, "acc": 0.97, "time": 0.95},
        "PACS (Radiology)": {"comp": 0.92, "acc": 0.94, "time": 0.90},
        "Badgernet (Maternity)": {"comp": 0.97, "acc": 0.96, "time": 0.93},
        "Nervecentre (e-Obs)": {"comp": 0.95, "acc": 0.92, "time": 0.94},
        "JAC (Pharmacy)": {"comp": 0.93, "acc": 0.91, "time": 0.87},
        "SystmOne (Community)": {"comp": 0.89, "acc": 0.88, "time": 0.85},
    }

    for month in months:
        for system in CLINICAL_SYSTEMS:
            profile = system_profiles[system]
            comp = np.clip(profile["comp"] + 0.03 * np.random.randn(), 0.75, 1.0)
            acc = np.clip(profile["acc"] + 0.03 * np.random.randn(), 0.75, 1.0)
            time_ = np.clip(profile["time"] + 0.04 * np.random.randn(), 0.70, 1.0)
            dq_score = round((comp * 0.35 + acc * 0.40 + time_ * 0.25) * 100, 1)
            records_checked = int(np.random.uniform(500, 5000))
            errors_found = int(records_checked * (1 - acc) * np.random.uniform(0.8, 1.2))

            records.append(
                {
                    "month": month,
                    "system": system,
                    "completeness_pct": round(comp * 100, 1),
                    "accuracy_pct": round(acc * 100, 1),
                    "timeliness_pct": round(time_ * 100, 1),
                    "dq_score": dq_score,
                    "records_checked": records_checked,
                    "errors_found": errors_found,
                }
            )

    return pd.DataFrame(records)


def generate_statutory_returns(
    start_date: str = "2024-04-01",
    periods: int = 12,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Generate statutory return submission tracking data.

    Returns a DataFrame with columns:
        month, return_name, frequency, recipient, deadline_date,
        submitted_date, days_before_deadline, on_time, quality_score
    """
    set_seed(seed)
    months = pd.date_range(start=start_date, periods=periods, freq="MS")
    records = []

    for month in months:
        for ret in STATUTORY_RETURNS:
            if ret["frequency"] == "Annual" and month.month != 7:
                continue  # Annual return only in July

            if ret["day_of_month_due"] is not None:
                deadline = month.replace(day=ret["day_of_month_due"])
            else:
                # Annual - due end of July
                deadline = month.replace(day=31)

            # Most submissions are on time; occasionally late
            days_early = int(np.random.exponential(3))
            if np.random.rand() < 0.08:  # 8% chance of being late
                days_early = -int(np.random.exponential(2)) - 1

            submitted = deadline - timedelta(days=days_early)
            on_time = submitted <= deadline
            quality_score = round(np.clip(np.random.normal(92, 5), 70, 100), 1)

            records.append(
                {
                    "month": month,
                    "return_name": ret["return_name"],
                    "frequency": ret["frequency"],
                    "recipient": ret["recipient"],
                    "deadline_date": deadline,
                    "submitted_date": submitted,
                    "days_before_deadline": (deadline - submitted).days,
                    "on_time": on_time,
                    "quality_score": quality_score,
                }
            )

    return pd.DataFrame(records)


def generate_cip_metrics(
    start_date: str = "2024-04-01",
    periods: int = 12,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Generate monthly CIP (Cost Improvement Programme) tracking data.

    Returns a DataFrame with columns:
        month, workstream, target_savings_k, actual_savings_k,
        variance_k, variance_pct, rag_status, cumulative_target_k,
        cumulative_actual_k
    """
    set_seed(seed)
    months = pd.date_range(start=start_date, periods=periods, freq="MS")
    records = []

    # Annual targets by workstream (in thousands GBP)
    annual_targets = {
        "Theatre Utilisation": 450,
        "Outpatient Transformation": 380,
        "Length of Stay Reduction": 520,
        "Workforce Optimisation": 600,
        "Medicines Optimisation": 280,
        "Procurement Savings": 340,
        "Coding Accuracy Improvement": 200,
        "Digital Pathway Redesign": 310,
    }

    for workstream in CIP_WORKSTREAMS:
        annual_target = annual_targets[workstream]
        monthly_target = annual_target / 12
        cumulative_target = 0.0
        cumulative_actual = 0.0

        for i, month in enumerate(months):
            target = round(monthly_target * np.random.uniform(0.85, 1.15), 1)
            # Performance varies: some workstreams overperform, some under
            performance_ratio = np.clip(np.random.normal(0.90, 0.15), 0.5, 1.3)
            actual = round(target * performance_ratio, 1)
            variance = round(actual - target, 1)
            variance_pct = round((variance / target) * 100, 1) if target > 0 else 0.0

            cumulative_target += target
            cumulative_actual += actual

            if variance_pct >= -5:
                rag = "Green"
            elif variance_pct >= -15:
                rag = "Amber"
            else:
                rag = "Red"

            records.append(
                {
                    "month": month,
                    "workstream": workstream,
                    "target_savings_k": target,
                    "actual_savings_k": actual,
                    "variance_k": variance,
                    "variance_pct": variance_pct,
                    "rag_status": rag,
                    "cumulative_target_k": round(cumulative_target, 1),
                    "cumulative_actual_k": round(cumulative_actual, 1),
                }
            )

    return pd.DataFrame(records)


def generate_pbr_data(
    start_date: str = "2024-04-01",
    periods: int = 12,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Generate monthly Payment by Results (PbR) analytics data.

    Returns a DataFrame with columns:
        month, hrg_chapter, hrg_code_prefix, spells, average_tariff_gbp,
        total_income_gbp, coding_accuracy_pct, unbundled_hrgs,
        short_stay_emergency_pct, readmission_rate_pct
    """
    set_seed(seed)
    months = pd.date_range(start=start_date, periods=periods, freq="MS")
    records = []

    # Base tariffs by HRG chapter
    base_tariffs = {
        "AA": 2800,
        "BZ": 1200,
        "DZ": 2100,
        "EB": 3500,
        "FZ": 2400,
        "HN": 4200,
        "KA": 1800,
        "LB": 2600,
        "MA": 2200,
        "NZ": 2900,
        "PA": 1900,
        "SA": 3100,
        "WH": 5500,
    }

    for month in months:
        seasonal = 1.0 + 0.1 * np.cos(2 * np.pi * (month.month - 1) / 12)
        for chapter_name, prefix in HRG_CHAPTERS:
            base_tariff = base_tariffs[prefix]
            spells = int(np.random.poisson(120 * seasonal))
            avg_tariff = round(base_tariff * np.random.uniform(0.9, 1.1), 2)
            total_income = round(spells * avg_tariff, 2)
            coding_accuracy = round(np.clip(np.random.normal(93, 3), 82, 100), 1)
            unbundled = int(spells * np.random.uniform(0.05, 0.20))
            short_stay_pct = round(np.clip(np.random.normal(35, 8), 10, 60), 1)
            readmission_rate = round(np.clip(np.random.normal(8.5, 2.5), 2, 18), 1)

            records.append(
                {
                    "month": month,
                    "hrg_chapter": chapter_name,
                    "hrg_code_prefix": prefix,
                    "spells": spells,
                    "average_tariff_gbp": avg_tariff,
                    "total_income_gbp": total_income,
                    "coding_accuracy_pct": coding_accuracy,
                    "unbundled_hrgs": unbundled,
                    "short_stay_emergency_pct": short_stay_pct,
                    "readmission_rate_pct": readmission_rate,
                }
            )

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Convenience: load all datasets
# ---------------------------------------------------------------------------


def load_all_data(seed: int = 42) -> dict:
    """
    Generate and return all datasets as a dictionary.

    Returns:
        dict with keys: patient_activity, data_quality, statutory_returns,
                        cip_metrics, pbr_data
    """
    return {
        "patient_activity": generate_patient_activity(seed=seed),
        "data_quality": generate_data_quality(seed=seed),
        "statutory_returns": generate_statutory_returns(seed=seed),
        "cip_metrics": generate_cip_metrics(seed=seed),
        "pbr_data": generate_pbr_data(seed=seed),
    }


if __name__ == "__main__":
    data = load_all_data()
    for name, df in data.items():
        print(f"{name}: {df.shape[0]} rows, {df.shape[1]} columns")
        print(df.head(3))
        print()
