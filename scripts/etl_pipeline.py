
import pandas as pd
from pathlib import Path
from sqlalchemy import text
from validate_etl import run_validation
from db_connection import engine
from etl_logger import start_pipeline_log, finish_pipeline_log


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def extract_data():
    print("\n--- EXTRACT PHASE ---")

    tables = ["payers", "facilities", "claims", "payments", "denials"]
    datasets = {}

    with engine.connect() as connection:
        for table in tables:
            datasets[table] = pd.read_sql(
                text(f"SELECT * FROM {table}"),
                connection
            )

            print(f"{table}: {len(datasets[table])} records extracted")

    return datasets


def transform_data(datasets):
    print("\n--- TRANSFORM PHASE ---")

    primary_keys = {
        "payers": "payer_id",
        "facilities": "facility_id",
        "claims": "claim_id",
        "payments": "payment_id",
        "denials": "denial_id"
    }

    for name, df in datasets.items():
        df = df.drop_duplicates()

        df = df.dropna(
            subset=[primary_keys[name]]
        )

        datasets[name] = df

        print(f"{name}: {len(df)} records after cleaning")

    for table, column in [
        ("claims", "claim_date"),
        ("payments", "payment_date"),
        ("denials", "denial_date")
    ]:
        datasets[table][column] = pd.to_datetime(
            datasets[table][column]
        )

    print("Date columns converted successfully")

    return datasets


def load_data(datasets):
    print("\n--- LOAD PHASE ---")

    loaded_counts = {}

    for name, df in datasets.items():
        output_path = OUTPUT_DIR / f"{name}cleaned.csv"

        df.to_csv(output_path, index=False)

        loaded_counts[name] = len(df)

        print(f"Saved {name}: {len(df)} records")

    return loaded_counts


def run_pipeline():

    log_data = start_pipeline_log()

    try:
        print("\nStarting RevCycleIQ ETL pipeline")

        # EXTRACT
        datasets = extract_data()

        log_data["extracted_records"] = sum(
            len(df) for df in datasets.values()
        )

        # TRANSFORM
        datasets = transform_data(datasets)

        log_data["transformed_records"] = sum(
            len(df) for df in datasets.values()
        )

        # LOAD
        # LOAD
        loaded_counts = load_data(datasets)

        log_data["loaded_records"] = sum(
        loaded_counts.values()
    )

# VALIDATE
        print("\n--- VALIDATION PHASE ---")


        validation_result = run_validation()

        log_data["validation_status"] = validation_result

        if validation_result != "PASSED":
            raise RuntimeError("ETL data validation failed")

        print("\nETL Pipeline Completed Successfully")

        finish_pipeline_log(
            log_data,
            status="SUCCESS"
        )


    except Exception as e:

        print(f"\nETL Pipeline Failed: {e}")

        finish_pipeline_log(
            log_data,
            status="FAILED",
            error_message=str(e)
        )

        raise


if __name__ == "__main__":
    run_pipeline()
