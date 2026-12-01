import numpy as np
import pandas as pd

print("RevCycleIQ - Data generation Started")
# generating random data

# Generate payer master data

payers = {
    "payer_id": [
        f"PAY{i:03d}" for i in range(1, 11)
    ],

    "payer_name": [
        "Medicare",
        "Medicaid",
        "Aetna",
        "UnitedHealthcare",
        "Cigna",
        "Humana",
        "Blue Cross Blue Shield",
        "Kaiser Permanente",
        "Anthem",
        "Molina Healthcare"
    ],

    "payer_type": [
        "Government",
        "Government",
        "Commercial",
        "Commercial",
        "Commercial",
        "Commercial",
        "Commercial",
        "Commercial",
        "Commercial",
        "Government"
    ]
}

payers_df = pd.DataFrame(payers)

payers_df.to_csv("data/payers.csv", index=False)

print("\nPAYER MASTER DATA")
print(payers_df)
print("\nTotal payers:", len(payers_df))


facilities={
    "facility_id": [
        f"FAC{i:03d}" for i in range(1,51)
    ],
    "facility_name": [
        f"Rehabilitation Facility {i}" for i in range(1,51)
    ],
     "facility_type": [
        np.random.choice(
            ["IRF", "SNF", "Acute Care", "Outpatient"]
        )
        for _ in range(50)
    ],

    "state": [
        np.random.choice(
            ["Texas", "California", "Florida",
             "New York", "Ohio", "Illinois"]
        )
        for _ in range(50)
    ]
}

facilities_df = pd.DataFrame(facilities)

print("\nFACILITY MASTER DATA")
print(facilities_df.head())

print("\nTotal Facilities:", len(facilities_df))

payers_df.to_csv("data/payers.csv", index=False)
facilities_df.to_csv("data/facilities.csv", index=False)
print("\n Master datasets generated successfully!")


# ==========================================
# GENERATE SYNTHETIC CLAIMS WITH RISK FEATURES
# ==========================================

NUM_Claims = 50000
np.random.seed(42)

claims = {
    "claim_id": [
        f"CLM{i:06d}" for i in range(1, NUM_Claims + 1)
    ],
    "patient_id": [
        f"PAT{np.random.randint(1, 15001):05d}"
        for _ in range(NUM_Claims)
    ],
    "facility_id": np.random.choice(
        facilities_df["facility_id"], NUM_Claims
    ),
    "payer_id": np.random.choice(
        payers_df["payer_id"], NUM_Claims
    ),
    "claim_amount": np.random.randint(
        5000, 100001, NUM_Claims
    ),
    "claim_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2025-01-01", "2026-10-31"),
            NUM_Claims
        )
    )
}

claims_df = pd.DataFrame(claims)

# Generate denial-related features
claims_df["authorization_status"] = np.random.choice(
    ["Approved", "Pending", "Missing"],
    NUM_Claims,
    p=[0.82, 0.10, 0.08]
)

claims_df["eligibility_verified"] = np.random.choice(
    ["Yes", "No"], NUM_Claims, p=[0.90, 0.10]
)

claims_df["documentation_complete"] = np.random.choice(
    ["Yes", "No"], NUM_Claims, p=[0.85, 0.15]
)

claims_df["timely_filing"] = np.random.choice(
    ["Yes", "No"], NUM_Claims, p=[0.92, 0.08]
)

claims_df["medical_necessity_supported"] = np.random.choice(
    ["Yes", "No"], NUM_Claims, p=[0.85, 0.15]
)

claims_df["modifier_mismatch"] = np.random.choice(
    ["Yes", "No"], NUM_Claims, p=[0.10, 0.90]
)

# Create a simulated denial probability
denial_probability = (
    0.08
    + 0.25 * (claims_df["authorization_status"] == "Missing")
    + 0.18 * (claims_df["eligibility_verified"] == "No")
    + 0.18 * (claims_df["documentation_complete"] == "No")
    + 0.12 * (claims_df["timely_filing"] == "No")
    + 0.15 * (claims_df["medical_necessity_supported"] == "No")
    + 0.15 * (claims_df["modifier_mismatch"] == "Yes")
)

denial_probability = denial_probability.clip(0, 0.95)

# Assign claim outcomes using the simulated probability
random_values = np.random.random(NUM_Claims)

claims_df["claim_status"] = np.where(
    random_values < denial_probability,
    "Denied",
    np.random.choice(
        ["Paid", "Pending", "Partially Paid"],
        NUM_Claims,
        p=[0.69, 0.19, 0.12]
    )
)

# Export claims
claims_df.to_csv("data/claims.csv", index=False)

print("\nCLAIMS GENERATED SUCCESSFULLY")
print("Total claims:", len(claims_df))

print("\nClaim status distribution:")
print(claims_df["claim_status"].value_counts())

print("\nDenial-related feature preview:")
print(
    claims_df[
        [
            "authorization_status",
            "eligibility_verified",
            "documentation_complete",
            "timely_filing",
            "medical_necessity_supported",
            "modifier_mismatch",
            "claim_status"
        ]
    ].head()
)



# Generate synthetic payment records

paid_claims = claims_df[
    claims_df["claim_status"].isin(
        ["Paid", "Partially Paid"]
    )
].copy()

payments = []

for _, claim in paid_claims.iterrows():

    if claim["claim_status"] == "Paid":
        payment_amount = claim["claim_amount"]

    else:
        payment_amount = np.random.randint(
            int(claim["claim_amount"] * 0.20),
            int(claim["claim_amount"] * 0.80)
        )

    # IMPORTANT: Keep this append INSIDE the for loop
    payments.append({
        "claim_id": claim["claim_id"],
        "payment_amount": payment_amount,
        "payment_date": (
            claim["claim_date"]
            + pd.to_timedelta(
                np.random.randint(1, 31), unit="D"
            )
        ),
        "payment_method": np.random.choice(
            ["EFT", "Check", "Wire Transfer"]
        )
    })

# Convert to DataFrame
payments_df = pd.DataFrame(payments)

# Generate unique payment IDs
payments_df.insert(
    0,
    "payment_id",
    [
        f"PAY{i:06d}"
        for i in range(1, len(payments_df) + 1)
    ]
)

# Export dataset
payments_df.to_csv("data/payments.csv", index=False)

print("\nPayments generated successfully!")
print("Total payment records:", len(payments_df))
print("Unique claims paid:", payments_df["claim_id"].nunique())
print("Duplicate payment IDs:", payments_df["payment_id"].duplicated().sum())
print("Total payment amount:", payments_df["payment_amount"].sum())
print("\nPayment dataset preview:")
print(payments_df.head())
print("\nTotal payment amount:", payments_df["payment_amount"].sum())

print("\nTotal payment records:", len(payments_df))
print("Unique claims paid:", payments_df["claim_id"].nunique())
print("Duplicate payment IDs:", payments_df["payment_id"].duplicated().sum())
print("Missing values:\n", payments_df.isnull().sum())



denied_claims=claims_df[
    claims_df["claim_status"]=="Denied"
].copy()

denial_reasons={
    "CO-4": "Procedure code inconsistent with modifier",
    "CO-16": "Missing or incomplete information",
    "CO-18": "Duplicate claim submission",
    "CO-29": "Filing deadline exceeded",
    "CO-50": "Medical necessity not established",
    "CO-97": "Service included in another procedure",
    "CO-109": "Claim submitted to incorrect payer",
    "CO-167": "Diagnosis not covered by payer"
}

denial_codes=list(denial_reasons.keys())

denials=[]
for _, claim in denied_claims.iterrows():
    denial_code=np.random.choice(denial_codes)
    denial_date=(
        claim["claim_date"]+pd.to_timedelta(np.random.randint(1,31),unit="D")
    )
    appeal_status=np.random.choice(
        ["Not Submitted", "Submitted", "In Review", "Resolved"],
        p=[0.35,0.25,0.20,0.20]
    )
    if appeal_status =="Not Submitted":
        appeal_outcome = "Not Applicable"
    elif appeal_status in ["Submitted", "In Review"]:
        appeal_outcome = "Pending"
    else:
        appeal_outcome = np.random.choice(
            ["Overturned", "Upheld"],
            p=[0.4, 0.6]
        )
    denials.append({
        "claim_id": claim["claim_id"],
        "denial_code": denial_code,
        "denial_reason": denial_reasons[denial_code],
        "denial_date": denial_date,
        "appeal_status": appeal_status,
        "appeal_outcome": appeal_outcome
    })
# Convert to DataFrame
denials_df = pd.DataFrame(denials)

# Add unique denial IDs
denials_df.insert(
    0,
    "denial_id",
    [
        f"DEN{i:06d}"
        for i in range(1, len(denials_df) + 1)
    ]
)

# Export denial dataset
denials_df.to_csv("data/denials.csv", index=False)

# Display results
print("\nDenial dataset generated successfully!")
print("Total denial records:", len(denials_df))

print("\nDenial dataset preview:")
print(denials_df.head())

print("\nDenial code distribution:")
print(denials_df["denial_code"].value_counts())

print("\nAppeal status distribution:")
print(denials_df["appeal_status"].value_counts())


# ==========================================
# FINAL DATASET VALIDATION
# ==========================================

print("\n========== DATASET VALIDATION ==========")

datasets = {
    "Payers": payers_df,
    "Facilities": facilities_df,
    "Claims": claims_df,
    "Payments": payments_df,
    "Denials": denials_df
}

for name, df in datasets.items():
    print(f"\n{name}")
    print("Records:", len(df))
    print("Columns:", df.columns.tolist())
    print("Missing values:", df.isnull().sum().sum())

print("\nAppeal Status Distribution:")
print(denials_df["appeal_status"].value_counts())

print("\nAll datasets generated and validated!")
