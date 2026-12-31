
import json
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

AUDIT_DIR = PROJECT_ROOT / "data" / "bronze" / "_metadata"


def save_audit_report(results: list[dict]) -> Path:

    AUDIT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc)

    batch_id = results[0]["batch_id"]

    report = {
        "batch_id": batch_id,
        "execution_timestamp": timestamp.isoformat(),
        "total_files": len(results),
        "total_records_read": sum(
            item["records_read"] for item in results
        ),
        "total_records_written": sum(
            item["records_written"] for item in results
        ),
        "status": (
            "SUCCESS"
            if all(item["status"] == "SUCCESS" for item in results)
            else "FAILED"
        ),
        "files": results,
    }

    output_file = AUDIT_DIR / f"{batch_id}.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return output_file
