
import streamlit as st
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT))

from models.predict_denial import predict_denial

st.set_page_config(
    page_title="Claim Risk Prediction | RevCycleIQ",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Claim Risk Prediction")
st.write(
    "Predict potential claim denials using our trained "
    "Machine Learning model."
)

st.info(
    "This is an experimental model trained on synthetic "
    "healthcare claims data."
)

st.subheader("Enter Claim Information")

with st.form("claim_prediction_form"):

    col1, col2 = st.columns(2)

    with col1:
        claim_amount = st.number_input(
            "Claim Amount ($)",
            min_value=1.0,
            value=45000.0
        )

        authorization_status = st.selectbox(
            "Authorization Status",
            ["Approved", "Pending", "Missing"]
        )

        eligibility_verified = st.selectbox(
            "Eligibility Verified",
            ["Yes", "No"]
        )

        documentation_complete = st.selectbox(
            "Documentation Complete",
            ["Yes", "No"]
        )

        timely_filing = st.selectbox(
            "Timely Filing",
            ["Yes", "No"]
        )

        medical_necessity_supported = st.selectbox(
            "Medical Necessity Supported",
            ["Yes", "No"]
        )

    with col2:
        modifier_mismatch = st.selectbox(
            "Modifier Mismatch",
            ["Yes", "No"]
        )

        payer_type = st.selectbox(
            "Payer Type",
            ["Government", "Commercial"]
        )

        facility_type = st.selectbox(
            "Facility Type",
            ["IRF", "SNF", "Acute Care", "Outpatient"]
        )

        state = st.selectbox(
            "Facility State",
            [
                "Texas",
                "California",
                "Florida",
                "New York",
                "Ohio",
                "Illinois"
            ]
        )

        claim_month = st.selectbox(
            "Claim Month",
            list(range(1, 13))
        )

        claim_day_of_week = st.selectbox(
            "Claim Day of Week",
            list(range(7)),
            format_func=lambda x: [
                "Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday", "Sunday"
            ][x]
        )

    submitted = st.form_submit_button(
        "Predict Denial Risk",
        use_container_width=True
    )


if submitted:

    claim_data = {
        "claim_amount": claim_amount,
        "authorization_status": authorization_status,
        "eligibility_verified": eligibility_verified,
        "documentation_complete": documentation_complete,
        "timely_filing": timely_filing,
        "medical_necessity_supported": medical_necessity_supported,
        "modifier_mismatch": modifier_mismatch,
        "payer_type": payer_type,
        "facility_type": facility_type,
        "state": state,
        "claim_month": claim_month,
        "claim_day_of_week": claim_day_of_week
    }

    try:
        result = predict_denial(claim_data)

        st.markdown("---")
        st.subheader("Prediction Results")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Denial Probability",
            f"{result['denial_probability'] * 100:.2f}%"
        )

        col2.metric(
            "Prediction",
            "Denied" if result["denial_prediction"] == 1
            else "Not Denied"
        )

        col3.metric(
            "Risk Level",
            result["risk_level"]
        )

        st.progress(
            min(result["denial_probability"], 1.0)
        )

        if result["risk_level"] == "High":
            st.error("High potential denial risk detected.")

        elif result["risk_level"] == "Medium":
            st.warning("Moderate potential denial risk detected.")

        else:
            st.success("Low potential denial risk detected.")

        st.caption(
            f"Experimental classification threshold: "
            f"{result['threshold']}"
        )

    except Exception as e:
        st.error(f"Prediction failed: {e}")

st.markdown("---")
st.caption(
    "RevCycleIQ | Experimental prediction using synthetic data. "
    "Not validated for real-world claim adjudication."
)
