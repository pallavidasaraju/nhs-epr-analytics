"""
Tests for the NHS EPR Analytics Dashboard.

Covers:
- Data generation correctness and structure
- Calculation logic
- Data integrity constraints
- Dashboard component data readiness
"""

import sys
import os
import pytest
import pandas as pd
import numpy as np

# Add the project root to path so we can import sample_data
sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)

from sample_data import (
    generate_patient_activity,
    generate_data_quality,
    generate_statutory_returns,
    generate_cip_metrics,
    generate_pbr_data,
    load_all_data,
    WARDS,
    WARD_BED_COUNTS,
    CLINICAL_SYSTEMS,
    CIP_WORKSTREAMS,
    HRG_CHAPTERS,
)


# ---------------------------------------------------------------------------
# Test 1: Patient activity data structure and constraints
# ---------------------------------------------------------------------------

class TestPatientActivity:
    """Tests for patient activity data generation."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.df = generate_patient_activity(periods=30, seed=42)

    def test_columns_present(self):
        """Patient activity DataFrame must contain all required columns."""
        expected_cols = {
            "date",
            "ward",
            "beds_available",
            "admissions",
            "discharges",
            "occupied_beds",
            "occupancy_rate",
        }
        assert expected_cols.issubset(set(self.df.columns))

    def test_all_wards_present(self):
        """All defined wards should appear in the data."""
        assert set(self.df["ward"].unique()) == set(WARDS)

    def test_occupancy_rate_bounded(self):
        """Occupancy rate must be between 0.0 and 1.0 inclusive."""
        assert self.df["occupancy_rate"].min() >= 0.0
        assert self.df["occupancy_rate"].max() <= 1.0

    def test_occupied_beds_do_not_exceed_available(self):
        """Occupied beds must never exceed beds available on any ward."""
        violations = self.df[self.df["occupied_beds"] > self.df["beds_available"]]
        assert len(violations) == 0, (
            f"Found {len(violations)} rows where occupied_beds > beds_available"
        )

    def test_admissions_non_negative(self):
        """Admissions count must be non-negative."""
        assert (self.df["admissions"] >= 0).all()

    def test_discharges_non_negative(self):
        """Discharges count must be non-negative."""
        assert (self.df["discharges"] >= 0).all()

    def test_bed_counts_match_constants(self):
        """Beds available should match the WARD_BED_COUNTS mapping."""
        for ward, expected_beds in WARD_BED_COUNTS.items():
            ward_data = self.df[self.df["ward"] == ward]
            assert (ward_data["beds_available"] == expected_beds).all(), (
                f"Ward '{ward}' has incorrect bed count"
            )

    def test_row_count(self):
        """Should have rows = days x wards."""
        expected = 30 * len(WARDS)
        assert len(self.df) == expected


# ---------------------------------------------------------------------------
# Test 2: Data quality data structure
# ---------------------------------------------------------------------------

class TestDataQuality:
    """Tests for data quality metrics generation."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.df = generate_data_quality(periods=6, seed=42)

    def test_columns_present(self):
        """Data quality DataFrame must contain all required columns."""
        expected_cols = {
            "month",
            "system",
            "completeness_pct",
            "accuracy_pct",
            "timeliness_pct",
            "dq_score",
            "records_checked",
            "errors_found",
        }
        assert expected_cols.issubset(set(self.df.columns))

    def test_all_systems_present(self):
        """All clinical systems must appear in the data."""
        assert set(self.df["system"].unique()) == set(CLINICAL_SYSTEMS)

    def test_percentages_bounded(self):
        """All percentage columns should be between 0 and 100."""
        for col in ["completeness_pct", "accuracy_pct", "timeliness_pct"]:
            assert self.df[col].min() >= 0, f"{col} has values below 0"
            assert self.df[col].max() <= 100, f"{col} has values above 100"

    def test_dq_score_is_weighted_average(self):
        """DQ score should be a weighted combination of the three dimensions."""
        for _, row in self.df.iterrows():
            expected = round(
                (row["completeness_pct"] * 0.35
                 + row["accuracy_pct"] * 0.40
                 + row["timeliness_pct"] * 0.25),
                1,
            )
            assert abs(row["dq_score"] - expected) < 0.2, (
                f"DQ score {row['dq_score']} != expected {expected}"
            )


# ---------------------------------------------------------------------------
# Test 3: Statutory returns
# ---------------------------------------------------------------------------

class TestStatutoryReturns:
    """Tests for statutory returns tracking data."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.df = generate_statutory_returns(periods=6, seed=42)

    def test_on_time_is_boolean(self):
        """on_time column should be boolean."""
        assert self.df["on_time"].dtype == bool

    def test_on_time_matches_dates(self):
        """on_time should be True iff submitted_date <= deadline_date."""
        for _, row in self.df.iterrows():
            expected = row["submitted_date"] <= row["deadline_date"]
            assert row["on_time"] == expected, (
                f"on_time mismatch for {row['return_name']} in {row['month']}"
            )

    def test_quality_score_bounded(self):
        """Quality score should be between 0 and 100."""
        assert self.df["quality_score"].min() >= 0
        assert self.df["quality_score"].max() <= 100


# ---------------------------------------------------------------------------
# Test 4: CIP metrics
# ---------------------------------------------------------------------------

class TestCIPMetrics:
    """Tests for CIP metrics data generation."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.df = generate_cip_metrics(periods=6, seed=42)

    def test_all_workstreams_present(self):
        """All CIP workstreams must appear in the data."""
        assert set(self.df["workstream"].unique()) == set(CIP_WORKSTREAMS)

    def test_rag_status_valid(self):
        """RAG status must be one of Green, Amber, Red."""
        valid_rag = {"Green", "Amber", "Red"}
        assert set(self.df["rag_status"].unique()).issubset(valid_rag)

    def test_variance_calculation(self):
        """Variance should equal actual minus target."""
        for _, row in self.df.iterrows():
            expected_var = round(row["actual_savings_k"] - row["target_savings_k"], 1)
            assert abs(row["variance_k"] - expected_var) < 0.2, (
                f"Variance mismatch: {row['variance_k']} != {expected_var}"
            )

    def test_cumulative_values_increase(self):
        """Cumulative values should be non-decreasing for each workstream."""
        for ws in CIP_WORKSTREAMS:
            ws_data = self.df[self.df["workstream"] == ws].sort_values("month")
            target_diffs = ws_data["cumulative_target_k"].diff().dropna()
            actual_diffs = ws_data["cumulative_actual_k"].diff().dropna()
            assert (target_diffs >= -0.1).all(), (
                f"Cumulative target decreased for {ws}"
            )
            assert (actual_diffs >= -0.1).all(), (
                f"Cumulative actual decreased for {ws}"
            )


# ---------------------------------------------------------------------------
# Test 5: PbR data
# ---------------------------------------------------------------------------

class TestPbRData:
    """Tests for Payment by Results data generation."""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.df = generate_pbr_data(periods=6, seed=42)

    def test_all_hrg_chapters_present(self):
        """All HRG chapters must appear in the data."""
        expected_prefixes = {prefix for _, prefix in HRG_CHAPTERS}
        actual_prefixes = set(self.df["hrg_code_prefix"].unique())
        assert expected_prefixes == actual_prefixes

    def test_income_calculation(self):
        """Total income should approximately equal spells x average tariff."""
        for _, row in self.df.iterrows():
            expected = round(row["spells"] * row["average_tariff_gbp"], 2)
            assert abs(row["total_income_gbp"] - expected) < 1.0, (
                f"Income mismatch: {row['total_income_gbp']} != {expected}"
            )

    def test_coding_accuracy_bounded(self):
        """Coding accuracy should be between 0 and 100."""
        assert self.df["coding_accuracy_pct"].min() >= 0
        assert self.df["coding_accuracy_pct"].max() <= 100

    def test_spells_positive(self):
        """Spells count must be non-negative."""
        assert (self.df["spells"] >= 0).all()


# ---------------------------------------------------------------------------
# Test 6: load_all_data integration
# ---------------------------------------------------------------------------

class TestLoadAllData:
    """Tests for the load_all_data convenience function."""

    def test_returns_all_keys(self):
        """load_all_data should return a dict with all five dataset keys."""
        data = load_all_data(seed=42)
        expected_keys = {
            "patient_activity",
            "data_quality",
            "statutory_returns",
            "cip_metrics",
            "pbr_data",
        }
        assert set(data.keys()) == expected_keys

    def test_all_values_are_dataframes(self):
        """All values in the dict should be pandas DataFrames."""
        data = load_all_data(seed=42)
        for key, val in data.items():
            assert isinstance(val, pd.DataFrame), f"{key} is not a DataFrame"

    def test_reproducibility(self):
        """Same seed should produce identical data."""
        data1 = load_all_data(seed=123)
        data2 = load_all_data(seed=123)
        for key in data1:
            pd.testing.assert_frame_equal(data1[key], data2[key])


# ---------------------------------------------------------------------------
# Test 7: Data generation with different seeds
# ---------------------------------------------------------------------------

class TestSeedVariation:
    """Tests that different seeds produce different data."""

    def test_different_seeds_produce_different_activity(self):
        """Different seeds should produce different patient activity data."""
        df1 = generate_patient_activity(periods=7, seed=1)
        df2 = generate_patient_activity(periods=7, seed=999)
        # Admissions totals should differ
        assert df1["admissions"].sum() != df2["admissions"].sum()

    def test_different_seeds_produce_different_pbr(self):
        """Different seeds should produce different PbR income."""
        df1 = generate_pbr_data(periods=3, seed=10)
        df2 = generate_pbr_data(periods=3, seed=50)
        assert df1["total_income_gbp"].sum() != df2["total_income_gbp"].sum()


# ---------------------------------------------------------------------------
# Test 8: Edge cases
# ---------------------------------------------------------------------------

class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_single_day_activity(self):
        """Generating 1 day of activity should produce len(WARDS) rows."""
        df = generate_patient_activity(periods=1, seed=42)
        assert len(df) == len(WARDS)

    def test_single_month_data_quality(self):
        """Generating 1 month of DQ data should produce len(CLINICAL_SYSTEMS) rows."""
        df = generate_data_quality(periods=1, seed=42)
        assert len(df) == len(CLINICAL_SYSTEMS)

    def test_single_month_cip(self):
        """Generating 1 month of CIP data should produce len(CIP_WORKSTREAMS) rows."""
        df = generate_cip_metrics(periods=1, seed=42)
        assert len(df) == len(CIP_WORKSTREAMS)

    def test_single_month_pbr(self):
        """Generating 1 month of PbR data should produce len(HRG_CHAPTERS) rows."""
        df = generate_pbr_data(periods=1, seed=42)
        assert len(df) == len(HRG_CHAPTERS)
