"""
NHS EPR Analytics Dashboard
============================
Streamlit dashboard demonstrating Electronic Patient Record reporting
capabilities for Gloucestershire Hospitals NHS Foundation Trust.

Author: Pallavi Dasaraju
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from sample_data import (
    generate_patient_activity,
    generate_data_quality,
    generate_statutory_returns,
    generate_cip_metrics,
    generate_pbr_data,
)

# ---------------------------------------------------------------------------
# Page configuration & NHS-style theming
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="NHS EPR Analytics Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# NHS colour palette
NHS_BLUE = "#005EB8"
NHS_DARK_BLUE = "#003087"
NHS_LIGHT_BLUE = "#41B6E6"
NHS_GREEN = "#009639"
NHS_AMBER = "#ED8B00"
NHS_RED = "#DA291C"
NHS_GREY = "#768692"
NHS_PALE_GREY = "#E8EDEE"

NHS_COLOURS = [
    NHS_BLUE, NHS_GREEN, NHS_LIGHT_BLUE, NHS_AMBER,
    NHS_RED, NHS_DARK_BLUE, NHS_GREY, "#AE2573", "#330072", "#7C2855",
]

RAG_COLOURS = {"Green": NHS_GREEN, "Amber": NHS_AMBER, "Red": NHS_RED}

# Custom CSS for NHS look and feel
st.markdown(
    f"""
    <style>
        .main .block-container {{
            padding-top: 1.5rem;
        }}
        h1, h2, h3 {{
            color: {NHS_DARK_BLUE};
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
        }}
        .stTabs [data-baseweb="tab"] {{
            background-color: {NHS_PALE_GREY};
            border-radius: 4px 4px 0 0;
            padding: 8px 20px;
            color: {NHS_DARK_BLUE};
            font-weight: 600;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {NHS_BLUE};
            color: white;
        }}
        .metric-card {{
            background: {NHS_PALE_GREY};
            border-left: 4px solid {NHS_BLUE};
            padding: 12px 16px;
            border-radius: 4px;
            margin-bottom: 8px;
        }}
        div[data-testid="stMetric"] {{
            background: {NHS_PALE_GREY};
            border-left: 4px solid {NHS_BLUE};
            padding: 12px 16px;
            border-radius: 4px;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.image(
        "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d3/"
        "National_Health_Service_%28England%29_logo.svg/400px-"
        "National_Health_Service_%28England%29_logo.svg.png",
        width=180,
    )
    st.markdown("---")
    st.markdown(f"### Gloucestershire Hospitals NHS FT")
    st.markdown("**EPR Analytics Dashboard**")
    st.markdown("---")
    st.markdown("**Reporting Period**")
    reporting_year = st.selectbox(
        "Financial Year",
        ["2024/25"],
        index=0,
    )
    st.markdown("---")
    st.caption("Proof of Concept -- Synthetic Data Only")
    st.caption("Built by Pallavi Dasaraju")


# ---------------------------------------------------------------------------
# Data loading (cached)
# ---------------------------------------------------------------------------

@st.cache_data
def load_patient_activity():
    return generate_patient_activity()


@st.cache_data
def load_data_quality():
    return generate_data_quality()


@st.cache_data
def load_statutory_returns():
    return generate_statutory_returns()


@st.cache_data
def load_cip_metrics():
    return generate_cip_metrics()


@st.cache_data
def load_pbr_data():
    return generate_pbr_data()


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    f"<h1 style='color:{NHS_DARK_BLUE}; margin-bottom:0;'>"
    "NHS EPR Analytics Dashboard</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    f"<p style='color:{NHS_GREY}; font-size:1.1em; margin-top:0;'>"
    "Gloucestershire Hospitals NHS Foundation Trust &mdash; "
    "Senior Information Analyst (EPR) Proof of Concept</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Patient Activity",
        "Data Quality",
        "Statutory Returns",
        "CIP Metrics",
        "PbR Analytics",
    ]
)


# ===== TAB 1: Patient Activity =============================================

with tab1:
    st.header("Patient Activity Analysis")
    df_activity = load_patient_activity()

    # Ward filter
    selected_wards = st.multiselect(
        "Filter by Ward",
        options=sorted(df_activity["ward"].unique()),
        default=sorted(df_activity["ward"].unique())[:5],
        key="pa_wards",
    )
    df_filtered = df_activity[df_activity["ward"].isin(selected_wards)]

    # KPI row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            "Total Admissions (YTD)",
            f"{df_filtered['admissions'].sum():,}",
        )
    with col2:
        st.metric(
            "Total Discharges (YTD)",
            f"{df_filtered['discharges'].sum():,}",
        )
    with col3:
        avg_occ = df_filtered["occupancy_rate"].mean() * 100
        st.metric("Avg Bed Occupancy", f"{avg_occ:.1f}%")
    with col4:
        total_beds = df_filtered.groupby("ward")["beds_available"].first().sum()
        st.metric("Total Beds (Selected)", f"{total_beds:,}")

    st.markdown("---")

    # Chart: Daily admissions trend
    daily_admissions = (
        df_filtered.groupby("date")["admissions"]
        .sum()
        .reset_index()
    )
    daily_admissions["7d_avg"] = daily_admissions["admissions"].rolling(7).mean()

    fig_adm = go.Figure()
    fig_adm.add_trace(
        go.Bar(
            x=daily_admissions["date"],
            y=daily_admissions["admissions"],
            name="Daily Admissions",
            marker_color=NHS_LIGHT_BLUE,
            opacity=0.5,
        )
    )
    fig_adm.add_trace(
        go.Scatter(
            x=daily_admissions["date"],
            y=daily_admissions["7d_avg"],
            name="7-Day Rolling Average",
            line=dict(color=NHS_DARK_BLUE, width=2),
        )
    )
    fig_adm.update_layout(
        title="Daily Admissions with 7-Day Rolling Average",
        xaxis_title="Date",
        yaxis_title="Admissions",
        template="plotly_white",
        height=400,
    )
    st.plotly_chart(fig_adm, use_container_width=True)

    # Chart: Bed occupancy heatmap by ward
    col_left, col_right = st.columns(2)

    with col_left:
        ward_monthly_occ = (
            df_filtered.assign(month=df_filtered["date"].dt.to_period("M").astype(str))
            .groupby(["ward", "month"])["occupancy_rate"]
            .mean()
            .reset_index()
        )
        pivot_occ = ward_monthly_occ.pivot(
            index="ward", columns="month", values="occupancy_rate"
        )
        fig_heat = px.imshow(
            pivot_occ.values * 100,
            labels=dict(x="Month", y="Ward", color="Occupancy %"),
            x=pivot_occ.columns.tolist(),
            y=pivot_occ.index.tolist(),
            color_continuous_scale=["white", NHS_LIGHT_BLUE, NHS_BLUE, NHS_RED],
            aspect="auto",
        )
        fig_heat.update_layout(
            title="Bed Occupancy by Ward and Month (%)",
            height=450,
        )
        st.plotly_chart(fig_heat, use_container_width=True)

    with col_right:
        ward_summary = (
            df_filtered.groupby("ward")
            .agg(
                total_admissions=("admissions", "sum"),
                total_discharges=("discharges", "sum"),
                avg_occupancy=("occupancy_rate", "mean"),
            )
            .reset_index()
        )
        ward_summary["avg_occupancy"] = (ward_summary["avg_occupancy"] * 100).round(1)
        fig_bar = px.bar(
            ward_summary.sort_values("total_admissions", ascending=True),
            y="ward",
            x="total_admissions",
            orientation="h",
            color="avg_occupancy",
            color_continuous_scale=[NHS_GREEN, NHS_AMBER, NHS_RED],
            labels={
                "total_admissions": "Total Admissions",
                "ward": "Ward",
                "avg_occupancy": "Avg Occupancy %",
            },
            title="Total Admissions by Ward (colour = occupancy)",
        )
        fig_bar.update_layout(height=450, template="plotly_white")
        st.plotly_chart(fig_bar, use_container_width=True)


# ===== TAB 2: Data Quality =================================================

with tab2:
    st.header("Data Quality Monitoring")
    df_dq = load_data_quality()

    # KPI row
    col1, col2, col3, col4 = st.columns(4)
    latest_month = df_dq["month"].max()
    latest_dq = df_dq[df_dq["month"] == latest_month]
    with col1:
        st.metric("Avg DQ Score (Latest)", f"{latest_dq['dq_score'].mean():.1f}%")
    with col2:
        st.metric(
            "Avg Completeness",
            f"{latest_dq['completeness_pct'].mean():.1f}%",
        )
    with col3:
        st.metric("Avg Accuracy", f"{latest_dq['accuracy_pct'].mean():.1f}%")
    with col4:
        st.metric("Avg Timeliness", f"{latest_dq['timeliness_pct'].mean():.1f}%")

    st.markdown("---")

    # Chart: DQ score trend by system
    fig_dq_trend = px.line(
        df_dq,
        x="month",
        y="dq_score",
        color="system",
        markers=True,
        color_discrete_sequence=NHS_COLOURS,
        labels={"dq_score": "DQ Score (%)", "month": "Month", "system": "System"},
        title="Data Quality Score Trend by Clinical System",
    )
    fig_dq_trend.update_layout(template="plotly_white", height=420)
    st.plotly_chart(fig_dq_trend, use_container_width=True)

    # Chart: Breakdown radar for latest month
    col_left, col_right = st.columns(2)

    with col_left:
        fig_radar = go.Figure()
        for system in latest_dq["system"].unique():
            row = latest_dq[latest_dq["system"] == system].iloc[0]
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=[
                        row["completeness_pct"],
                        row["accuracy_pct"],
                        row["timeliness_pct"],
                        row["completeness_pct"],  # close the polygon
                    ],
                    theta=["Completeness", "Accuracy", "Timeliness", "Completeness"],
                    name=system,
                )
            )
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[70, 100])),
            title=f"DQ Dimensions by System ({latest_month.strftime('%b %Y')})",
            height=450,
            template="plotly_white",
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with col_right:
        fig_errors = px.bar(
            latest_dq.sort_values("errors_found", ascending=True),
            y="system",
            x="errors_found",
            orientation="h",
            color="dq_score",
            color_continuous_scale=[NHS_RED, NHS_AMBER, NHS_GREEN],
            labels={
                "errors_found": "Errors Found",
                "system": "Clinical System",
                "dq_score": "DQ Score",
            },
            title=f"Errors Found by System ({latest_month.strftime('%b %Y')})",
        )
        fig_errors.update_layout(height=450, template="plotly_white")
        st.plotly_chart(fig_errors, use_container_width=True)


# ===== TAB 3: Statutory Returns =============================================

with tab3:
    st.header("Statutory Returns Tracking")
    df_sr = load_statutory_returns()

    # KPI row
    col1, col2, col3 = st.columns(3)
    with col1:
        on_time_pct = df_sr["on_time"].mean() * 100
        st.metric("On-Time Submission Rate", f"{on_time_pct:.1f}%")
    with col2:
        avg_quality = df_sr["quality_score"].mean()
        st.metric("Avg Submission Quality", f"{avg_quality:.1f}%")
    with col3:
        total_returns = len(df_sr)
        st.metric("Total Returns Tracked", f"{total_returns}")

    st.markdown("---")

    # Table: Current month status
    latest_sr_month = df_sr["month"].max()
    latest_sr = df_sr[df_sr["month"] == latest_sr_month].copy()
    latest_sr["status"] = latest_sr["on_time"].map(
        {True: "On Time", False: "LATE"}
    )
    latest_sr["rag"] = latest_sr.apply(
        lambda r: "Green"
        if r["days_before_deadline"] >= 3
        else ("Amber" if r["days_before_deadline"] >= 0 else "Red"),
        axis=1,
    )

    st.subheader(f"Submission Status -- {latest_sr_month.strftime('%B %Y')}")

    # Display as a styled dataframe
    display_cols = [
        "return_name",
        "recipient",
        "deadline_date",
        "submitted_date",
        "days_before_deadline",
        "status",
        "quality_score",
        "rag",
    ]
    st.dataframe(
        latest_sr[display_cols].rename(
            columns={
                "return_name": "Return",
                "recipient": "Recipient",
                "deadline_date": "Deadline",
                "submitted_date": "Submitted",
                "days_before_deadline": "Days Early",
                "status": "Status",
                "quality_score": "Quality %",
                "rag": "RAG",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("---")

    # Chart: Compliance trend over time
    monthly_compliance = (
        df_sr.groupby("month")
        .agg(
            on_time_pct=("on_time", "mean"),
            avg_quality=("quality_score", "mean"),
        )
        .reset_index()
    )
    monthly_compliance["on_time_pct"] *= 100

    fig_comp = make_subplots(specs=[[{"secondary_y": True}]])
    fig_comp.add_trace(
        go.Bar(
            x=monthly_compliance["month"],
            y=monthly_compliance["on_time_pct"],
            name="On-Time %",
            marker_color=NHS_GREEN,
            opacity=0.7,
        ),
        secondary_y=False,
    )
    fig_comp.add_trace(
        go.Scatter(
            x=monthly_compliance["month"],
            y=monthly_compliance["avg_quality"],
            name="Avg Quality Score",
            line=dict(color=NHS_DARK_BLUE, width=2),
            mode="lines+markers",
        ),
        secondary_y=True,
    )
    fig_comp.update_layout(
        title="Monthly Submission Compliance & Quality",
        template="plotly_white",
        height=400,
    )
    fig_comp.update_yaxes(title_text="On-Time %", secondary_y=False)
    fig_comp.update_yaxes(title_text="Quality Score", secondary_y=True)
    st.plotly_chart(fig_comp, use_container_width=True)

    # Chart: Returns by recipient
    col_left, col_right = st.columns(2)
    with col_left:
        by_recipient = (
            df_sr.groupby("recipient")["on_time"]
            .mean()
            .reset_index()
        )
        by_recipient["on_time"] *= 100
        fig_rec = px.bar(
            by_recipient,
            x="recipient",
            y="on_time",
            color="recipient",
            color_discrete_sequence=[NHS_BLUE, NHS_DARK_BLUE, NHS_LIGHT_BLUE],
            labels={"on_time": "On-Time %", "recipient": "Recipient"},
            title="On-Time Rate by Recipient Organisation",
        )
        fig_rec.update_layout(
            template="plotly_white", height=350, showlegend=False
        )
        st.plotly_chart(fig_rec, use_container_width=True)

    with col_right:
        by_return = (
            df_sr.groupby("return_name")["on_time"]
            .mean()
            .reset_index()
            .sort_values("on_time")
        )
        by_return["on_time"] *= 100
        fig_ret = px.bar(
            by_return,
            y="return_name",
            x="on_time",
            orientation="h",
            color="on_time",
            color_continuous_scale=[NHS_RED, NHS_AMBER, NHS_GREEN],
            labels={"on_time": "On-Time %", "return_name": "Return"},
            title="On-Time Rate by Statutory Return",
        )
        fig_ret.update_layout(template="plotly_white", height=350)
        st.plotly_chart(fig_ret, use_container_width=True)


# ===== TAB 4: CIP Metrics ==================================================

with tab4:
    st.header("Cost Improvement Programme (CIP) Metrics")
    df_cip = load_cip_metrics()

    # KPI row
    col1, col2, col3, col4 = st.columns(4)
    total_target = df_cip["target_savings_k"].sum()
    total_actual = df_cip["actual_savings_k"].sum()
    total_variance = total_actual - total_target
    with col1:
        st.metric("Total Target (YTD)", f"£{total_target:,.0f}k")
    with col2:
        st.metric("Total Achieved (YTD)", f"£{total_actual:,.0f}k")
    with col3:
        st.metric(
            "Variance",
            f"£{total_variance:,.0f}k",
            delta=f"{(total_variance / total_target * 100):.1f}%",
        )
    with col4:
        green_count = (df_cip["rag_status"] == "Green").sum()
        total_count = len(df_cip)
        st.metric("Green RAG Months", f"{green_count}/{total_count}")

    st.markdown("---")

    # Chart: Cumulative target vs actual by workstream
    latest_cip = df_cip[df_cip["month"] == df_cip["month"].max()]
    fig_cip_bar = go.Figure()
    fig_cip_bar.add_trace(
        go.Bar(
            name="Cumulative Target",
            x=latest_cip["workstream"],
            y=latest_cip["cumulative_target_k"],
            marker_color=NHS_GREY,
        )
    )
    fig_cip_bar.add_trace(
        go.Bar(
            name="Cumulative Actual",
            x=latest_cip["workstream"],
            y=latest_cip["cumulative_actual_k"],
            marker_color=NHS_BLUE,
        )
    )
    fig_cip_bar.update_layout(
        title="Cumulative Savings: Target vs Actual by Workstream",
        barmode="group",
        template="plotly_white",
        xaxis_tickangle=-35,
        height=450,
        yaxis_title="Savings (£k)",
    )
    st.plotly_chart(fig_cip_bar, use_container_width=True)

    # Chart: Monthly RAG status heatmap
    col_left, col_right = st.columns(2)

    with col_left:
        rag_pivot = df_cip.pivot_table(
            index="workstream",
            columns=df_cip["month"].dt.strftime("%Y-%m"),
            values="rag_status",
            aggfunc="first",
        )
        rag_numeric = rag_pivot.replace({"Green": 2, "Amber": 1, "Red": 0})
        fig_rag = px.imshow(
            rag_numeric.values,
            x=rag_numeric.columns.tolist(),
            y=rag_numeric.index.tolist(),
            color_continuous_scale=[NHS_RED, NHS_AMBER, NHS_GREEN],
            labels=dict(x="Month", y="Workstream", color="RAG"),
            aspect="auto",
        )
        fig_rag.update_layout(
            title="RAG Status by Workstream and Month",
            height=450,
        )
        fig_rag.update_coloraxes(showscale=False)
        st.plotly_chart(fig_rag, use_container_width=True)

    with col_right:
        # Waterfall-style variance chart
        ws_variance = (
            df_cip.groupby("workstream")
            .agg(total_variance=("variance_k", "sum"))
            .reset_index()
            .sort_values("total_variance")
        )
        fig_wf = px.bar(
            ws_variance,
            y="workstream",
            x="total_variance",
            orientation="h",
            color="total_variance",
            color_continuous_scale=[NHS_RED, NHS_PALE_GREY, NHS_GREEN],
            color_continuous_midpoint=0,
            labels={
                "total_variance": "Variance (£k)",
                "workstream": "Workstream",
            },
            title="Total Variance by Workstream (YTD)",
        )
        fig_wf.update_layout(height=450, template="plotly_white")
        st.plotly_chart(fig_wf, use_container_width=True)


# ===== TAB 5: PbR Analytics ================================================

with tab5:
    st.header("Payment by Results (PbR) Analytics")
    df_pbr = load_pbr_data()

    # KPI row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_income = df_pbr["total_income_gbp"].sum()
        st.metric("Total PbR Income (YTD)", f"£{total_income / 1e6:,.2f}M")
    with col2:
        total_spells = df_pbr["spells"].sum()
        st.metric("Total Spells", f"{total_spells:,}")
    with col3:
        avg_coding = df_pbr["coding_accuracy_pct"].mean()
        st.metric("Avg Coding Accuracy", f"{avg_coding:.1f}%")
    with col4:
        avg_readmit = df_pbr["readmission_rate_pct"].mean()
        st.metric("Avg Readmission Rate", f"{avg_readmit:.1f}%")

    st.markdown("---")

    # Chart: Income by HRG chapter
    income_by_hrg = (
        df_pbr.groupby("hrg_chapter")
        .agg(
            total_income=("total_income_gbp", "sum"),
            total_spells=("spells", "sum"),
            avg_tariff=("average_tariff_gbp", "mean"),
            avg_coding=("coding_accuracy_pct", "mean"),
        )
        .reset_index()
        .sort_values("total_income", ascending=True)
    )

    fig_income = px.bar(
        income_by_hrg,
        y="hrg_chapter",
        x="total_income",
        orientation="h",
        color="avg_coding",
        color_continuous_scale=[NHS_RED, NHS_AMBER, NHS_GREEN],
        labels={
            "total_income": "Total Income (£)",
            "hrg_chapter": "HRG Chapter",
            "avg_coding": "Coding Accuracy %",
        },
        title="Total PbR Income by HRG Chapter (colour = coding accuracy)",
    )
    fig_income.update_layout(height=500, template="plotly_white")
    st.plotly_chart(fig_income, use_container_width=True)

    # Charts: Trends
    col_left, col_right = st.columns(2)

    with col_left:
        monthly_income = (
            df_pbr.groupby("month")["total_income_gbp"].sum().reset_index()
        )
        fig_mi = px.area(
            monthly_income,
            x="month",
            y="total_income_gbp",
            labels={"total_income_gbp": "Income (£)", "month": "Month"},
            title="Monthly PbR Income Trend",
            color_discrete_sequence=[NHS_BLUE],
        )
        fig_mi.update_layout(height=380, template="plotly_white")
        st.plotly_chart(fig_mi, use_container_width=True)

    with col_right:
        monthly_coding = (
            df_pbr.groupby("month")["coding_accuracy_pct"].mean().reset_index()
        )
        fig_cod = px.line(
            monthly_coding,
            x="month",
            y="coding_accuracy_pct",
            markers=True,
            labels={
                "coding_accuracy_pct": "Coding Accuracy %",
                "month": "Month",
            },
            title="Monthly Average Coding Accuracy",
            color_discrete_sequence=[NHS_DARK_BLUE],
        )
        fig_cod.add_hline(
            y=95,
            line_dash="dash",
            line_color=NHS_GREEN,
            annotation_text="95% Target",
        )
        fig_cod.update_layout(height=380, template="plotly_white")
        st.plotly_chart(fig_cod, use_container_width=True)

    # Chart: Short stay vs readmission scatter
    st.subheader("Casemix Analysis: Short Stay vs Readmission Rate")
    chapter_analysis = (
        df_pbr.groupby("hrg_chapter")
        .agg(
            avg_short_stay=("short_stay_emergency_pct", "mean"),
            avg_readmission=("readmission_rate_pct", "mean"),
            total_spells=("spells", "sum"),
            avg_tariff=("average_tariff_gbp", "mean"),
        )
        .reset_index()
    )
    fig_scatter = px.scatter(
        chapter_analysis,
        x="avg_short_stay",
        y="avg_readmission",
        size="total_spells",
        color="avg_tariff",
        hover_name="hrg_chapter",
        color_continuous_scale=[NHS_LIGHT_BLUE, NHS_BLUE, NHS_DARK_BLUE],
        labels={
            "avg_short_stay": "Avg Short Stay Emergency %",
            "avg_readmission": "Avg Readmission Rate %",
            "total_spells": "Total Spells",
            "avg_tariff": "Avg Tariff (£)",
        },
        title="HRG Chapter Analysis: Short Stay vs Readmission (size = volume, colour = tariff)",
    )
    fig_scatter.update_layout(height=480, template="plotly_white")
    st.plotly_chart(fig_scatter, use_container_width=True)


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.markdown("---")
st.markdown(
    f"<p style='text-align:center; color:{NHS_GREY}; font-size:0.85em;'>"
    "NHS EPR Analytics Dashboard &mdash; Proof of Concept &mdash; Synthetic Data Only<br>"
    "Built by Pallavi Dasaraju | "
    "<a href='https://github.com/pallavidasaraju'>GitHub</a> | "
    "<a href='https://www.linkedin.com/in/pallavi-dasaraju-4442a73b6/'>LinkedIn</a>"
    "</p>",
    unsafe_allow_html=True,
)
