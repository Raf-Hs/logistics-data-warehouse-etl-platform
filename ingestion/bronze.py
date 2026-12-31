
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd

from ingestion.readers import (
    read_source_file,
    validate_dataframe,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"


def ingest_file(
    source_file: Path,
    batch_id: str | None = None,
) -> dict:

    source_file = Path(source_file)

    df = read_source_file(source_file)
    validate_dataframe(df)

    batch_id = batch_id or str(uuid4())

    ingested_at = datetime.now(timezone.utc)

    # Preserve the original business columns.
    bronze_df = df.copy()

    # Add technical metadata.
    bronze_df["_ingested_at"] = ingested_at.isoformat()
    bronze_df["_source_file"] = source_file.name
    bronze_df["_batch_id"] = batch_id

    # Generate deterministic hashes from business data.
    record_hashes = pd.util.hash_pandas_object(
        df.astype(str),
        index=False,
    )

    bronze_df["_record_hash"] = record_hashes.map(
        lambda value: f"{value:016x}"
    )

    # Determine the source system.
    source_system = source_file.parent.name.lower()

    output_dir = BRONZE_DIR / source_system
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{source_file.stem}.parquet"

    bronze_df.to_parquet(
        output_file,
        engine="pyarrow",
        index=False,
    )

    return {
        "source_file": str(source_file),
        "output_file": str(output_file),
        "source_system": source_system,
        "batch_id": batch_id,
        "records_read": len(df),
        "records_written": len(bronze_df),
        "status": "SUCCESS",
        "ingested_at": ingested_at.isoformat(),
    }
