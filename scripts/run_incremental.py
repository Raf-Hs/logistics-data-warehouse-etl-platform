from pathlib import Path
from uuid import uuid4

import pandas as pd

from transformations.incremental.engine import (
    apply_incremental_batch,
)
from transformations.incremental.watermark import (
    update_watermark,
)

ROOT = Path(__file__).resolve().parents[1]

SILVER_DIR = ROOT / "data" / "silver"
CURRENT_DIR = SILVER_DIR / "current"
HISTORY_DIR = SILVER_DIR / "history"


DATASETS = {
    "erp/customers": "customer_id",
    "erp/suppliers": "supplier_id",
    "erp/products": "product_id",
    "erp/product_suppliers": "product_supplier_id",
    "wms/warehouses": "warehouse_id",
    "wms/inventory": "inventory_id",
    "tms/carriers": "carrier_id",
    "tms/shipments": "shipment_id",
    "tms/shipment_items": "shipment_item_id",
    "tms/shipment_events": "event_id",
}


def main():

    CURRENT_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)

    batch_id = str(uuid4())

    totals = {
        "inserted": 0,
        "updated": 0,
        "unchanged": 0,
    }

    print("\nINCREMENTAL PROCESSING STARTED\n")

    for dataset, business_key in DATASETS.items():
        incoming_file = SILVER_DIR / f"{dataset}.parquet"

        current_file = CURRENT_DIR / f"{dataset}.parquet"
        history_file = HISTORY_DIR / f"{dataset}.parquet"

        if not incoming_file.exists():
            raise FileNotFoundError(f"Silver input not found: {incoming_file}")

        incoming = pd.read_parquet(incoming_file)

        if current_file.exists():
            current = pd.read_parquet(current_file)
        else:
            current = pd.DataFrame()

        result = apply_incremental_batch(
            incoming=incoming,
            current=current,
            business_key=business_key,
        )

        current_file.parent.mkdir(parents=True, exist_ok=True)
        history_file.parent.mkdir(parents=True, exist_ok=True)

        result["current"].to_parquet(
            current_file,
            index=False,
        )

        result["history"].to_parquet(
            history_file,
            index=False,
        )

        update_watermark(
            dataset=dataset,
            batch_id=batch_id,
            inserted=result["inserted"],
            updated=result["updated"],
            unchanged=result["unchanged"],
        )

        for metric in totals:
            totals[metric] += result[metric]

        print(
            f"{dataset}: "
            f"INSERT={result['inserted']} | "
            f"UPDATE={result['updated']} | "
            f"UNCHANGED={result['unchanged']}"
        )

    print("\nINCREMENTAL PROCESSING COMPLETED")

    print(f"Batch: {batch_id}")
    print(f"Inserted: {totals['inserted']}")
    print(f"Updated: {totals['updated']}")
    print(f"Unchanged: {totals['unchanged']}")


if __name__ == "__main__":
    main()
