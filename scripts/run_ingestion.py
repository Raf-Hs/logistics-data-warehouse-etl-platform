
from pathlib import Path
from uuid import uuid4
import sys

from ingestion.bronze import ingest_file
from ingestion.audit import save_audit_report


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def main():

    print("\n================================")
    print("LOGISTICS DATA INGESTION")
    print("================================\n")

    batch_id = str(uuid4())

    source_files = sorted(
        list(RAW_DIR.rglob("*.csv"))
        + list(RAW_DIR.rglob("*.json"))
    )

    if not source_files:
        raise FileNotFoundError(
            "No CSV or JSON files found in data/raw"
        )

    results = []

    for source_file in source_files:

        print(f"Processing: {source_file.name}")

        try:
            result = ingest_file(
                source_file,
                batch_id=batch_id,
            )

            results.append(result)

            print(
                f"SUCCESS: {result['records_written']} records"
            )

        except Exception as error:

            print(f"FAILED: {error}")

            results.append({
                "source_file": str(source_file),
                "batch_id": batch_id,
                "records_read": 0,
                "records_written": 0,
                "status": "FAILED",
                "error": str(error),
            })

    audit_file = save_audit_report(results)

    print("\n================================")
    print("INGESTION SUMMARY")
    print("================================")

    print(f"Batch ID: {batch_id}")
    print(f"Files processed: {len(results)}")
    print(
        "Records written:",
        sum(r["records_written"] for r in results),
    )
    print(f"Audit report: {audit_file}")

    if any(r["status"] == "FAILED" for r in results):
        print("\nIngestion completed with errors.")
        sys.exit(1)

    print("\nAll files ingested successfully.")


if __name__ == "__main__":
    main()
