import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyodbc
from dotenv import load_dotenv

from transformations.data_vault.hashing import generate_hash_key

ROOT = Path(__file__).resolve().parents[2]
SILVER_DIR = ROOT / "data" / "silver"


LINK_CONFIG = {
    "tms/shipments": [
        {
            "table": "LinkShipmentCustomer",
            "hash_column": "shipment_customer_hk",
            "source": "TMS",
            "columns": [
                (
                    "shipment_id",
                    "HubShipment",
                    "shipment_id",
                    "shipment_hk",
                    "shipment_hk",
                ),
                (
                    "customer_id",
                    "HubCustomer",
                    "customer_id",
                    "customer_hk",
                    "customer_hk",
                ),
            ],
        },
        {
            "table": "LinkShipmentCarrier",
            "hash_column": "shipment_carrier_hk",
            "source": "TMS",
            "columns": [
                (
                    "shipment_id",
                    "HubShipment",
                    "shipment_id",
                    "shipment_hk",
                    "shipment_hk",
                ),
                ("carrier_id", "HubCarrier", "carrier_id", "carrier_hk", "carrier_hk"),
            ],
        },
        {
            "table": "LinkShipmentOriginWarehouse",
            "hash_column": "shipment_origin_hk",
            "source": "TMS",
            "columns": [
                (
                    "shipment_id",
                    "HubShipment",
                    "shipment_id",
                    "shipment_hk",
                    "shipment_hk",
                ),
                (
                    "origin_warehouse_id",
                    "HubWarehouse",
                    "warehouse_id",
                    "warehouse_hk",
                    "warehouse_hk",
                ),
            ],
        },
        {
            "table": "LinkShipmentDestinationWarehouse",
            "hash_column": "shipment_destination_hk",
            "source": "TMS",
            "columns": [
                (
                    "shipment_id",
                    "HubShipment",
                    "shipment_id",
                    "shipment_hk",
                    "shipment_hk",
                ),
                (
                    "destination_warehouse_id",
                    "HubWarehouse",
                    "warehouse_id",
                    "warehouse_hk",
                    "warehouse_hk",
                ),
            ],
        },
    ],
    "erp/product_suppliers": [
        {
            "table": "LinkProductSupplier",
            "hash_column": "product_supplier_hk",
            "source": "ERP",
            "columns": [
                ("product_id", "HubProduct", "product_id", "product_hk", "product_hk"),
                (
                    "supplier_id",
                    "HubSupplier",
                    "supplier_id",
                    "supplier_hk",
                    "supplier_hk",
                ),
            ],
        },
    ],
    "tms/shipment_items": [
        {
            "table": "LinkShipmentItem",
            "hash_column": "shipment_item_link_hk",
            "source": "TMS",
            "columns": [
                (
                    "shipment_id",
                    "HubShipment",
                    "shipment_id",
                    "shipment_hk",
                    "shipment_hk",
                ),
                (
                    "shipment_item_id",
                    "HubShipmentItem",
                    "shipment_item_id",
                    "shipment_item_hk",
                    "shipment_item_hk",
                ),
                ("product_id", "HubProduct", "product_id", "product_hk", "product_hk"),
            ],
        },
    ],
    "wms/inventory": [
        {
            "table": "LinkInventory",
            "hash_column": "inventory_hk",
            "source": "WMS",
            "columns": [
                (
                    "warehouse_id",
                    "HubWarehouse",
                    "warehouse_id",
                    "warehouse_hk",
                    "warehouse_hk",
                ),
                ("product_id", "HubProduct", "product_id", "product_hk", "product_hk"),
            ],
        },
    ],
    "tms/shipment_events": [
        {
            "table": "LinkShipmentEvent",
            "hash_column": "shipment_event_link_hk",
            "source": "TMS",
            "columns": [
                (
                    "shipment_id",
                    "HubShipment",
                    "shipment_id",
                    "shipment_hk",
                    "shipment_hk",
                ),
                (
                    "event_id",
                    "HubShipmentEvent",
                    "event_id",
                    "shipment_event_hk",
                    "shipment_event_hk",
                ),
            ],
        },
    ],
}


def get_hub_lookup(
    connection: pyodbc.Connection,
    table: str,
    business_key_column: str,
    hash_column: str,
) -> dict[str, bytes]:
    """Retrieve business-key to Hub-hash-key mappings."""

    sql = f"""
        SELECT {business_key_column}, {hash_column}
        FROM dv.{table};
    """

    with connection.cursor() as cursor:
        rows = cursor.execute(sql).fetchall()

    return {str(row[0]): bytes(row[1]) for row in rows}


def prepare_link_records(
    df: pd.DataFrame,
    config: dict,
    hub_lookups: dict[str, dict[str, bytes]],
) -> list[tuple]:
    """Resolve Hub references and generate deterministic Link records."""

    columns = config["columns"]
    source = config["source"]

    source_columns = [column[0] for column in columns]

    missing_columns = [column for column in source_columns if column not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing relationship columns: {missing_columns}")

    relationships = df[source_columns].drop_duplicates()

    if relationships.isna().any().any():
        raise ValueError(f"Null relationship keys found in {config['table']}")

    records = []
    load_datetime = datetime.now(timezone.utc).replace(tzinfo=None)

    for row in relationships.itertuples(index=False, name=None):
        hub_hashes = []

        for value, column_config in zip(row, columns, strict=True):
            (
                source_column,
                hub_table,
                business_key_column,
                hub_hash_column,
                link_fk_column,
            ) = column_config

            lookup_key = f"{hub_table}.{business_key_column}"

            if lookup_key not in hub_lookups:
                hub_lookups[lookup_key] = get_hub_lookup(
                    connection=hub_lookups["_connection"],
                    table=hub_table,
                    business_key_column=business_key_column,
                    hash_column=hub_hash_column,
                )

            business_key = str(value)
            hub_hash = hub_lookups[lookup_key].get(business_key)

            if hub_hash is None:
                raise ValueError(
                    f"Hub record not found: "
                    f"{hub_table}.{business_key_column}={business_key}"
                )

            hub_hashes.append(hub_hash)

        link_hash = generate_hash_key(
            source,
            *[hub_hash.hex() for hub_hash in hub_hashes],
        )

        records.append(
            (
                link_hash,
                *hub_hashes,
                load_datetime,
                source,
            )
        )

    return records


def load_link(
    connection: pyodbc.Connection,
    df: pd.DataFrame,
    config: dict,
) -> int:
    """Insert new Link relationships into SQL Server."""

    hub_lookups = {
        "_connection": connection,
    }

    records = prepare_link_records(
        df=df,
        config=config,
        hub_lookups=hub_lookups,
    )

    table = config["table"]
    hash_column = config["hash_column"]
    fk_columns = [column[4] for column in config["columns"]]

    insert_columns = [
        hash_column,
        *fk_columns,
        "load_datetime",
        "record_source",
    ]

    placeholders = ", ".join("?" for _ in insert_columns)
    column_sql = ", ".join(insert_columns)

    sql = f"""
        INSERT INTO dv.{table} ({column_sql})
        SELECT {placeholders}
        WHERE NOT EXISTS (
            SELECT 1
            FROM dv.{table}
            WHERE {hash_column} = ?
        );
    """

    inserted = 0

    with connection.cursor() as cursor:
        for record in records:
            cursor.execute(
                sql,
                *record,
                record[0],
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

    print("\nSTARTING DATA VAULT LINK LOADING\n")

    total_inserted = 0

    with pyodbc.connect(connection_string) as connection:
        for dataset, configurations in LINK_CONFIG.items():
            file_path = SILVER_DIR / f"{dataset}.parquet"

            if not file_path.exists():
                raise FileNotFoundError(f"Silver dataset not found: {file_path}")

            df = pd.read_parquet(file_path)

            for config in configurations:
                inserted = load_link(
                    connection=connection,
                    df=df,
                    config=config,
                )

                total_inserted += inserted

                print(f"{config['table']}: {inserted} new relationships")

    print("\nDATA VAULT LINK LOADING COMPLETED")
    print(f"Total new Link records: {total_inserted}")


if __name__ == "__main__":
    main()
