
import joblib
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "logistic_regression.joblib"

# Our selected experimental threshold
THRESHOLD = 0.35

model = joblib.load(MODEL_PATH)


def predict_denial(claim_data):

    # Convert input into a DataFrame
    input_df = pd.DataFrame([claim_data])

    # Predict denial probability
    probability = model.predict_proba(input_df)[0][1]

    # Apply selected threshold
    prediction = int(probability >= THRESHOLD)

    risk_level = (
        "High" if probability >= 0.60
        else "Medium" if probability >= THRESHOLD
        else "Low"
    )

    return {
        "denial_probability": round(float(probability), 4),
        "denial_prediction": prediction,
        "risk_level": risk_level,
        "threshold": THRESHOLD
    }


if __name__ == "__main__":

    sample_claim = {
        "claim_amount": 45000,
        "authorization_status": "Missing",
        "eligibility_verified": "No",
        "documentation_complete": "No",
        "timely_filing": "Yes",
        "medical_necessity_supported": "No",
        "modifier_mismatch": "Yes",
        "payer_type": "Commercial",
        "facility_type": "IRF",
        "state": "Texas",
        "claim_month": 5,
        "claim_day_of_week": 2
    }

    result = predict_denial(sample_claim)

    print("\nREV CYCLE IQ - DENIAL PREDICTION")
    print("=" * 40)
    print("Denial probability:", result["denial_probability"])
    print("Denial prediction:", result["denial_prediction"])
    print("Risk level:", result["risk_level"])
    print("Threshold:", result["threshold"])
