
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"

EXPECTED_COUNTS = {
    "payers": 10,
    "facilities": 50,
    "claims": 50000,
    "payments": 32733,
    "denials": 9629
}

PRIMARY_KEYS = {
    "payers": "payer_id",
    "facilities": "facility_id",
    "claims": "claim_id",
    "payments": "payment_id",
    "denials": "denial_id"
}


def run_validation():

    print("\nREV CYCLEIQ ETL VALIDATION")
    print("-" * 65)

    results = {}

    for table, expected in EXPECTED_COUNTS.items():

        file_path = DATA_DIR / f"{table}cleaned.csv"
        primary_key = PRIMARY_KEYS[table]

        try:
            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            df = pd.read_csv(file_path)

            if df.empty:
                raise ValueError("Dataset is empty")

            if primary_key not in df.columns:
                raise ValueError(
                    f"Missing primary key column: {primary_key}"
                )

            count_valid = len(df) == expected
            null_valid = df[primary_key].notna().all()
            duplicate_valid = not df[primary_key].duplicated().any()

            checks = [
                count_valid,
                null_valid,
                duplicate_valid
            ]

            status = "PASS" if all(checks) else "FAILED"

            results[table] = status

            print(f"\nTable: {table}")
            print(f"Expected records: {expected}")
            print(f"Actual records:   {len(df)}")
            print(f"Primary key nulls: {'PASS' if null_valid else 'FAILED'}")
            print(f"Duplicate keys:    {'PASS' if duplicate_valid else 'FAILED'}")
            print(f"Record count:      {'PASS' if count_valid else 'FAILED'}")
            print(f"Table status:      {status}")

        except Exception as e:
            results[table] = "FAILED"
            print(f"\n{table}: FAILED - {e}")

    print("\n" + "-" * 65)

    overall_status = (
        "PASSED"
        if all(status == "PASS" for status in results.values())
        else "FAILED"
    )

    print(f"OVERALL VALIDATION: {overall_status}")

    return overall_status


if __name__ == "__main__":
    run_validation()
