
import streamlit as st
import pandas as pd
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT / "scripts"))

from db_connection import engine

st.set_page_config(
    page_title="Claims Overview | RevCycleIQ",
    page_icon="🏥",
    layout="wide"
)

st.title("📋 Claims Overview")
st.write("Explore and analyze individual healthcare claims.")

@st.cache_data(ttl=60)
def load_claims():

    query = """
        SELECT
            c.claim_id,
            c.patient_id,
            c.claim_date,
            c.claim_amount,
            c.claim_status,
            p.payer_name,
            p.payer_type,
            f.facility_name,
            f.facility_type,
            f.state,
            c.authorization_status,
            c.eligibility_verified,
            c.documentation_complete,
            c.timely_filing,
            c.medical_necessity_supported,
            c.modifier_mismatch
        FROM claims c
        JOIN payers p
            ON c.payer_id = p.payer_id
        JOIN facilities f
            ON c.facility_id = f.facility_id
        ORDER BY c.claim_date DESC;
    """

    return pd.read_sql(query, engine)


try:
    df = load_claims()

    st.subheader("Search and Filters")

    search = st.text_input(
        "Search by Claim ID",
        placeholder="Example: CLM000001"
    )

    col1, col2, col3 = st.columns(3)

    statuses = ["All"] + sorted(
        df["claim_status"].dropna().unique().tolist()
    )

    payers = ["All"] + sorted(
        df["payer_type"].dropna().unique().tolist()
    )

    facilities = ["All"] + sorted(
        df["facility_type"].dropna().unique().tolist()
    )

    with col1:
        selected_status = st.selectbox(
            "Claim Status", statuses
        )

    with col2:
        selected_payer = st.selectbox(
            "Payer Type", payers
        )

    with col3:
        selected_facility = st.selectbox(
            "Facility Type", facilities
        )

    filtered_df = df.copy()

    if search:
        filtered_df = filtered_df[
            filtered_df["claim_id"].str.contains(
                search, case=False, na=False
            )
        ]

    if selected_status != "All":
        filtered_df = filtered_df[
            filtered_df["claim_status"] == selected_status
        ]

    if selected_payer != "All":
        filtered_df = filtered_df[
            filtered_df["payer_type"] == selected_payer
        ]

    if selected_facility != "All":
        filtered_df = filtered_df[
            filtered_df["facility_type"] == selected_facility
        ]

    st.markdown("---")

    col1, col2 = st.columns(2)

    col1.metric(
        "Filtered Claims",
        f"{len(filtered_df):,}"
    )

    col2.metric(
        "Filtered Claim Amount",
        f"${filtered_df['claim_amount'].sum():,.2f}"
    )

    st.subheader("Claim Records")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Claims CSV",
        data=csv,
        file_name="revcycleiq_filtered_claims.csv",
        mime="text/csv"
    )

    st.caption(
        "RevCycleIQ | Synthetic healthcare claims data"
    )

except Exception as e:
    st.error(f"Unable to load claims: {e}")
