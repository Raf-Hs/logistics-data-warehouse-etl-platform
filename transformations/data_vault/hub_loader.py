import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyodbc
from dotenv import load_dotenv

from transformations.data_vault.hashing import generate_hash_key

ROOT = Path(__file__).resolve().parents[2]
SILVER_DIR = ROOT / "data" / "silver"

HUB_CONFIG = {
    "erp/customers": {
        "table": "HubCustomer",
        "key_column": "customer_id",
        "hash_column": "customer_hk",
        "record_source": "ERP",
    },
    "erp/suppliers": {
        "table": "HubSupplier",
        "key_column": "supplier_id",
        "hash_column": "supplier_hk",
        "record_source": "ERP",
    },
    "erp/products": {
        "table": "HubProduct",
        "key_column": "product_id",
        "hash_column": "product_hk",
        "record_source": "ERP",
    },
    "wms/warehouses": {
        "table": "HubWarehouse",
        "key_column": "warehouse_id",
        "hash_column": "warehouse_hk",
        "record_source": "WMS",
    },
    "tms/carriers": {
        "table": "HubCarrier",
        "key_column": "carrier_id",
        "hash_column": "carrier_hk",
        "record_source": "TMS",
    },
    "tms/shipments": {
        "table": "HubShipment",
        "key_column": "shipment_id",
        "hash_column": "shipment_hk",
        "record_source": "TMS",
    },
    "tms/shipment_items": {
        "table": "HubShipmentItem",
        "key_column": "shipment_item_id",
        "hash_column": "shipment_item_hk",
        "record_source": "TMS",
    },
    "tms/shipment_events": {
        "table": "HubShipmentEvent",
        "key_column": "event_id",
        "hash_column": "shipment_event_hk",
        "record_source": "TMS",
    },
}


def prepare_hub_records(
    df: pd.DataFrame,
    key_column: str,
    hash_column: str,
    record_source: str,
) -> list[tuple]:
    """Prepare unique Hub records from a Silver DataFrame."""

    if key_column not in df.columns:
        raise ValueError(f"Missing business key column: {key_column}")

    if df[key_column].isna().any():
        raise ValueError(f"Null business keys found in {key_column}")

    if df[key_column].duplicated().any():
        raise ValueError(f"Duplicate business keys found in {key_column}")

    load_datetime = datetime.now(timezone.utc).replace(tzinfo=None)
    records = []

    for business_key in df[key_column]:
        business_key = str(business_key)

        hash_key = generate_hash_key(
            record_source,
            business_key,
        )

        records.append(
            (
                hash_key,
                business_key,
                load_datetime,
                record_source,
            )
        )

    return records


def load_hub(
    connection: pyodbc.Connection,
    df: pd.DataFrame,
    table: str,
    key_column: str,
    hash_column: str,
    record_source: str,
) -> int:
    """Insert new Hub records without modifying existing records."""

    records = prepare_hub_records(
        df=df,
        key_column=key_column,
        hash_column=hash_column,
        record_source=record_source,
    )

    sql = f"""
        INSERT INTO dv.{table} (
            {hash_column},
            {key_column},
            load_datetime,
            record_source
        )
        SELECT ?, ?, ?, ?
        WHERE NOT EXISTS (
            SELECT 1
            FROM dv.{table}
            WHERE {key_column} = ?
              AND record_source = ?
        );
    """

    inserted = 0

    with connection.cursor() as cursor:
        for record in records:
            hash_key, business_key, load_datetime, source = record

            cursor.execute(
                sql,
                hash_key,
                business_key,
                load_datetime,
                source,
                business_key,
                source,
            )

            if cursor.rowcount > 0:
                inserted += cursor.rowcount

    connection.commit()

    return inserted


def main():
    load_dotenv(ROOT / ".env")

    connection_string = os.getenv("SQLSERVER_CONNECTION_STRING")

    if not connection_string:
        raise RuntimeError("SQLSERVER_CONNECTION_STRING is missing from .env")

    print("\nSTARTING DATA VAULT HUB LOADING\n")

    total_inserted = 0

    with pyodbc.connect(connection_string) as connection:
        for dataset, config in HUB_CONFIG.items():
            file_path = SILVER_DIR / f"{dataset}.parquet"

            if not file_path.exists():
                raise FileNotFoundError(f"Silver dataset not found: {file_path}")

            df = pd.read_parquet(file_path)

            inserted = load_hub(
                connection=connection,
                df=df,
                table=config["table"],
                key_column=config["key_column"],
                hash_column=config["hash_column"],
                record_source=config["record_source"],
            )

            total_inserted += inserted

            print(
                f"{dataset}: {inserted} new Hub records from {len(df)} source records"
            )

    print("\nDATA VAULT HUB LOADING COMPLETED")
    print(f"Total new Hub records: {total_inserted}")


if __name__ == "__main__":
    main()
