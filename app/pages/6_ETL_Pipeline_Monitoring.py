
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

# Project path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

LOG_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "etl_execution_log.csv"
)

st.set_page_config(
    page_title="ETL Pipeline Monitoring | RevCycleIQ",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ ETL Pipeline Monitoring")

st.write(
    "Monitor ETL execution history, processing metrics, "
    "pipeline duration, and data validation results."
)

# Refresh button
if st.button("🔄 Refresh Monitoring Data"):
    st.rerun()

# Load execution history
if LOG_FILE.exists():

    df = pd.read_csv(LOG_FILE)

    if not df.empty:

        df["start_time"] = pd.to_datetime(df["start_time"])
        df["end_time"] = pd.to_datetime(df["end_time"])

        df = df.sort_values("start_time")

        latest = df.iloc[-1]

        # KPI calculations
        total_runs = len(df)
        successful_runs = (df["status"] == "SUCCESS").sum()
        failed_runs = (df["status"] == "FAILED").sum()
        avg_duration = df["duration_seconds"].mean()

        st.subheader("Pipeline Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Runs", total_runs)
        col2.metric("Successful Runs", successful_runs)
        col3.metric("Failed Runs", failed_runs)
        col4.metric(
            "Average Duration",
            f"{avg_duration:.2f} sec"
        )

        st.divider()

        st.subheader("Latest Pipeline Execution")

        col1, col2, col3 = st.columns(3)

        col1.metric("Latest Status", latest["status"])
        col2.metric(
            "Latest Duration",
            f"{latest['duration_seconds']:.2f} sec"
        )
        col3.metric(
            "Validation",
            latest["validation_status"]
        )

        st.write(f"**Run ID:** `{latest['run_id']}`")
        st.write(f"**Started:** {latest['start_time']}")

        st.divider()

        # Record processing metrics
        st.subheader("Record Processing Metrics")

        record_data = pd.DataFrame({
            "Stage": [
                "Extracted",
                "Transformed",
                "Loaded"
            ],
            "Records": [
                latest["extracted_records"],
                latest["transformed_records"],
                latest["loaded_records"]
            ]
        })

        fig = px.bar(
            record_data,
            x="Stage",
            y="Records",
            text="Records",
            title="Latest Run - Records Processed"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # Execution duration chart
        st.subheader("Pipeline Execution History")

        duration_fig = px.line(
            df,
            x="start_time",
            y="duration_seconds",
            markers=True,
            title="Execution Duration Over Time"
        )

        st.plotly_chart(
            duration_fig,
            use_container_width=True
        )

        st.divider()

        # Validation history
        st.subheader("Data Validation History")

        validation_fig = px.pie(
            df,
            names="validation_status",
            title="Validation Status Distribution"
        )

        st.plotly_chart(
            validation_fig,
            use_container_width=True
        )

        st.divider()

        # Execution history
        st.subheader("Complete Execution History")

        display_columns = [
            "run_id",
            "start_time",
            "duration_seconds",
            "status",
            "extracted_records",
            "transformed_records",
            "loaded_records",
            "validation_status",
            "error_message"
        ]

        st.dataframe(
            df[display_columns].sort_values(
                "start_time",
                ascending=False
            ),
            use_container_width=True
        )

        # Download logs
        st.download_button(
            "📥 Download Execution Logs",
            data=df.to_csv(index=False),
            file_name="revcycleiq_etl_logs.csv",
            mime="text/csv"
        )

    else:
        st.warning("The ETL execution log is empty.")

else:
    st.warning(
        "No ETL execution log found. Run the ETL pipeline first."
    )

st.caption(
    "RevCycleIQ | ETL Monitoring | Synthetic educational data"
)
