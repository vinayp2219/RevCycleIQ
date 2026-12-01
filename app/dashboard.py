
import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

# Locate project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT / "scripts"))

from db_connection import engine

# Page configuration
st.set_page_config(
    page_title="RevCycleIQ",
    page_icon="🏥",
    layout="wide"
)

# Dashboard title
st.title("🏥 RevCycleIQ")
st.subheader("Healthcare Revenue Cycle Intelligence Platform")

st.markdown(
    "Monitor claims, payments, accounts receivable and denial performance."
)

# Load dashboard data
@st.cache_data(ttl=60)
def load_dashboard_data():

    claims_query = """
        SELECT claim_id, claim_amount, claim_status
        FROM claims;
    """

    payments_query = """
        SELECT payment_amount
        FROM payments;
    """

    denials_query = """
        SELECT denial_code, denial_reason
        FROM denials;
    """

    claims = pd.read_sql(claims_query, engine)
    payments = pd.read_sql(payments_query, engine)
    denials = pd.read_sql(denials_query, engine)

    return claims, payments, denials


try:
    claims, payments, denials = load_dashboard_data()

    # Calculate KPIs
    total_claims = len(claims)
    total_billed = claims["claim_amount"].sum()
    total_payments = payments["payment_amount"].sum()
    total_denials = len(denials)

    denial_rate = (
        total_denials / total_claims * 100
        if total_claims > 0 else 0
    )

    outstanding_ar = total_billed - total_payments

    # KPI section
    st.markdown("## Revenue Cycle Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Claims",
        f"{total_claims:,}"
    )

    col2.metric(
        "Total Billed",
        f"${total_billed:,.0f}"
    )

    col3.metric(
        "Total Payments",
        f"${total_payments:,.0f}"
    )

    col4.metric(
        "Denial Rate",
        f"{denial_rate:.2f}%"
    )

    col5, col6 = st.columns(2)

    col5.metric(
        "Denied Claims",
        f"{total_denials:,}"
    )

    col6.metric(
        "Outstanding Balance (Approx.)",
        f"${outstanding_ar:,.0f}"
    )

    # Claims status chart
    st.markdown("---")
    st.subheader("Claims Status Distribution")

    status_data = (
        claims["claim_status"]
        .value_counts()
        .reset_index()
    )

    status_data.columns = ["Claim Status", "Count"]

    fig_status = px.pie(
        status_data,
        names="Claim Status",
        values="Count",
        hole=0.45,
        title="Distribution of Claims by Status"
    )

    st.plotly_chart(fig_status, use_container_width=True)

    # Denial reason chart
    st.markdown("---")
    st.subheader("Denial Analysis")

    denial_data = (
        denials["denial_reason"]
        .value_counts()
        .reset_index()
    )

    denial_data.columns = ["Denial Reason", "Count"]

    fig_denials = px.bar(
        denial_data,
        x="Count",
        y="Denial Reason",
        orientation="h",
        title="Claims by Denial Reason"
    )

    st.plotly_chart(fig_denials, use_container_width=True)

    # Footer
    st.markdown("---")
    st.caption(
        "RevCycleIQ | Prototype using synthetic healthcare claims data"
    )

except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.info(
        "Check that PostgreSQL is running and your database connection is configured."
    )
