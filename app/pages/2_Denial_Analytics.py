
import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT / "scripts"))

from db_connection import engine

st.set_page_config(
    page_title="Denial Analytics | RevCycleIQ",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Denial Analytics")
st.write("Analyze claim denials, payer trends and appeal outcomes.")

@st.cache_data(ttl=60)
def load_denial_data():

    query = """
        SELECT
            d.denial_id,
            d.claim_id,
            d.denial_code,
            d.denial_reason,
            d.denial_date,
            d.appeal_status,
            d.appeal_outcome,
            c.claim_amount,
            p.payer_name,
            p.payer_type,
            f.facility_type,
            f.state
        FROM denials d
        JOIN claims c
            ON d.claim_id = c.claim_id
        JOIN payers p
            ON c.payer_id = p.payer_id
        JOIN facilities f
            ON c.facility_id = f.facility_id;
    """

    return pd.read_sql(query, engine)


try:
    df = load_denial_data()

    # KPI calculations
    total_denials = len(df)
    denied_amount = df["claim_amount"].sum()

    resolved_appeals = (
        df["appeal_status"] == "Resolved"
    ).sum()

    overturned_appeals = (
        df["appeal_outcome"] == "Overturned"
    ).sum()

    overturn_rate = (
        overturned_appeals / resolved_appeals * 100
        if resolved_appeals > 0 else 0
    )

    # KPI display
    st.subheader("Denial Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Denials", f"{total_denials:,}")

    col2.metric(
        "Denied Claim Amount",
        f"${denied_amount:,.0f}"
    )

    col3.metric(
        "Resolved Appeals",
        f"{resolved_appeals:,}"
    )

    col4.metric(
        "Appeal Overturn Rate",
        f"{overturn_rate:.2f}%"
    )

    st.markdown("---")

    # Denial reason analysis
    st.subheader("Denial Reasons")

    reason_data = (
        df.groupby("denial_reason")
        .size()
        .reset_index(name="denial_count")
        .sort_values("denial_count", ascending=False)
    )

    fig_reason = px.bar(
        reason_data,
        x="denial_count",
        y="denial_reason",
        orientation="h",
        title="Denials by Reason",
        labels={
            "denial_count": "Number of Denials",
            "denial_reason": "Denial Reason"
        }
    )

    st.plotly_chart(
        fig_reason,
        use_container_width=True
    )

    # Denial code analysis
    st.subheader("Denial Code Distribution")

    code_data = (
        df["denial_code"]
        .value_counts()
        .reset_index()
    )

    code_data.columns = ["Denial Code", "Count"]

    fig_code = px.pie(
        code_data,
        names="Denial Code",
        values="Count",
        hole=0.4,
        title="Denials by Code"
    )

    st.plotly_chart(
        fig_code,
        use_container_width=True
    )

    # Appeal analysis
    st.markdown("---")
    st.subheader("Appeal Status Analysis")

    appeal_data = (
        df["appeal_status"]
        .value_counts()
        .reset_index()
    )

    appeal_data.columns = ["Appeal Status", "Count"]

    fig_appeal = px.bar(
        appeal_data,
        x="Appeal Status",
        y="Count",
        title="Appeal Status Distribution"
    )

    st.plotly_chart(
        fig_appeal,
        use_container_width=True
    )

    # Payer analysis
    st.subheader("Denials by Payer")

    payer_data = (
        df.groupby("payer_name")
        .size()
        .reset_index(name="denial_count")
        .sort_values("denial_count", ascending=False)
    )

    fig_payer = px.bar(
        payer_data,
        x="payer_name",
        y="denial_count",
        title="Denial Count by Payer",
        labels={
            "payer_name": "Payer",
            "denial_count": "Denial Count"
        }
    )

    st.plotly_chart(
        fig_payer,
        use_container_width=True
    )

    # Detailed denial records
    st.markdown("---")
    st.subheader("Denial Records")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "RevCycleIQ | Analytics based on synthetic healthcare claims data"
    )

except Exception as e:
    st.error(f"Unable to load denial analytics: {e}")
