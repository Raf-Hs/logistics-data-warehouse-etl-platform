import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

STATE_DIR = ROOT / "data" / "silver" / "state"


def get_watermark(dataset: str) -> dict | None:

    file_path = STATE_DIR / f"{dataset.replace('/', '_')}.json"

    if not file_path.exists():
        return None

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def update_watermark(
    dataset: str,
    batch_id: str,
    inserted: int,
    updated: int,
    unchanged: int,
) -> None:

    STATE_DIR.mkdir(parents=True, exist_ok=True)

    file_path = STATE_DIR / f"{dataset.replace('/', '_')}.json"

    state = {
        "dataset": dataset,
        "last_batch_id": batch_id,
        "last_processed_at": datetime.now(timezone.utc).isoformat(),
        "inserted": inserted,
        "updated": updated,
        "unchanged": unchanged,
        "status": "SUCCESS",
    }

    temp_file = file_path.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(state, file, indent=4)

    os.replace(temp_file, file_path)
