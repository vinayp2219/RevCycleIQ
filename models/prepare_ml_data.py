
import pandas as pd
import sys
from pathlib import Path
from sklearn.model_selection import train_test_split

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT / "scripts"))

from db_connection import engine

print("Loading claims data from PostgreSQL...")

# Retrieve claims and related payer/facility information
query = """
SELECT
    c.claim_id,
    c.claim_amount,
    c.claim_date,
    c.claim_status,
    c.authorization_status,
    c.eligibility_verified,
    c.documentation_complete,
    c.timely_filing,
    c.medical_necessity_supported,
    c.modifier_mismatch,
    p.payer_type,
    f.facility_type,
    f.state
FROM claims c
JOIN payers p
    ON c.payer_id = p.payer_id
JOIN facilities f
    ON c.facility_id = f.facility_id;
"""

df = pd.read_sql(query, engine)

print("Records loaded:", len(df))

# Create target variable
# 1 = Denied, 0 = Not denied
df["is_denied"] = (df["claim_status"] == "Denied").astype(int)

# Extract date-based features
df["claim_date"] = pd.to_datetime(df["claim_date"])
df["claim_month"] = df["claim_date"].dt.month
df["claim_day_of_week"] = df["claim_date"].dt.day_of_week

# Select model input features
features = [
    "claim_amount",
    "authorization_status",
    "eligibility_verified",
    "documentation_complete",
    "timely_filing",
    "medical_necessity_supported",
    "modifier_mismatch",
    "payer_type",
    "facility_type",
    "state",
    "claim_month",
    "claim_day_of_week"
]

X = df[features]
y = df["is_denied"]

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Save processed datasets
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

X_train.to_csv(OUTPUT_DIR / "X_train.csv", index=False)
X_test.to_csv(OUTPUT_DIR / "X_test.csv", index=False)
y_train.to_csv(OUTPUT_DIR / "y_train.csv", index=False)
y_test.to_csv(OUTPUT_DIR / "y_test.csv", index=False)

print("\nML DATA PREPARATION COMPLETED")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Total features:", len(features))

print("\nTraining target distribution:")
print(y_train.value_counts())

print("\nTesting target distribution:")
print(y_test.value_counts())

print("\nFeatures used:")
for feature in features:
    print("-", feature)
