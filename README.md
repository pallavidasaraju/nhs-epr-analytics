# NHS EPR Analytics Dashboard

A Streamlit-based proof-of-concept dashboard demonstrating Electronic Patient Record (EPR) reporting and analytics capabilities for NHS hospital trusts.

## Overview

This dashboard was built to showcase analytical skills relevant to the **Senior Information Analyst (EPR)** role at **Gloucestershire Hospitals NHS Foundation Trust**. It demonstrates proficiency in healthcare data analysis, statutory reporting, and operational intelligence using synthetic NHS-style data.

## Dashboard Sections

| Tab | Description |
|-----|-------------|
| **Patient Activity** | Admissions, discharges, and bed occupancy analysis by ward with trend visualisation |
| **Data Quality** | Completeness, accuracy, and timeliness metrics across clinical systems (TrakCare, ARIA, ICE, etc.) |
| **Statutory Returns** | NHS England submission tracking with deadline compliance and RAG status |
| **CIP Metrics** | Cost Improvement Programme tracking with savings targets and actuals by workstream |
| **PbR Analytics** | Payment by Results analysis including HRG casemix, spell-level coding accuracy, and income modelling |

## Tech Stack

- **Python 3.10+**
- **Streamlit** -- interactive dashboard framework
- **Pandas** -- data manipulation and aggregation
- **Plotly** -- interactive charts and visualisations
- **NumPy** -- synthetic data generation

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Running Tests

```bash
pytest tests/ -v
```

## Data

All data is **synthetic** and generated at runtime by `sample_data.py`. No real patient data is used. The synthetic data is designed to reflect realistic NHS operational patterns including seasonal variation, ward-level differences, and typical data quality profiles.

## Author

Pallavi Dasaraju
