
import csv
from pathlib import Path
from datetime import datetime
import uuid

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_ROOT / "data" / "processed"
LOG_FILE = LOG_DIR / "etl_execution_log.csv"

LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_COLUMNS = [
    "run_id",
    "start_time",
    "end_time",
    "duration_seconds",
    "status",
    "extracted_records",
    "transformed_records",
    "loaded_records",
    "validation_status",
    "error_message"
]


def create_run_id():
    return str(uuid.uuid4())


def start_pipeline_log():
    return {
        "run_id": create_run_id(),
        "start_time": datetime.now(),
        "end_time": None,
        "duration_seconds": 0,
        "status": "RUNNING",
        "extracted_records": 0,
        "transformed_records": 0,
        "loaded_records": 0,
        "validation_status": "NOT_RUN",
        "error_message": ""
    }


def finish_pipeline_log(log_data, status, error_message=""):
    log_data["end_time"] = datetime.now()

    log_data["duration_seconds"] = round(
        (log_data["end_time"] - log_data["start_time"]).total_seconds(),
        2
    )

    log_data["status"] = status
    log_data["error_message"] = error_message

    file_exists = LOG_FILE.exists()

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=LOG_COLUMNS)

        if not file_exists:
            writer.writeheader()

        row = log_data.copy()
        row["start_time"] = row["start_time"].isoformat()
        row["end_time"] = row["end_time"].isoformat()

        writer.writerow(row)

    print(f"\nPipeline log saved: {LOG_FILE}")
