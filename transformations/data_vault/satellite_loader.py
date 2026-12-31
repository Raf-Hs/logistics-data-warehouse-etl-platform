import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyodbc
from dotenv import load_dotenv

from transformations.data_vault.hashing import generate_hashdiff

ROOT = Path(__file__).resolve().parents[2]
SILVER_DIR = ROOT / "data" / "silver"


# Each parent definition identifies the Hub or Link
# that owns the Satellite.

SATELLITE_CONFIG = {
    "erp/customers": {
        "table": "SatCustomerDetails",
        "source": "ERP",
        "parent": {
            "type": "hub",
            "table": "HubCustomer",
            "hash_column": "customer_hk",
            "keys": [
                (
                    "customer_id",
                    "HubCustomer",
                    "customer_id",
                    "customer_hk",
                    "customer_hk",
                ),
            ],
        },
        "attributes": [
            "customer_name",
            "email",
            "phone",
            "country",
            "city",
        ],
    },
    "erp/suppliers": {
        "table": "SatSupplierDetails",
        "source": "ERP",
        "parent": {
            "type": "hub",
            "table": "HubSupplier",
            "hash_column": "supplier_hk",
            "keys": [
                (
                    "supplier_id",
                    "HubSupplier",
                    "supplier_id",
                    "supplier_hk",
                    "supplier_hk",
                ),
            ],
        },
        "attributes": [
            "supplier_name",
            "country",
            "contact_email",
        ],
    },
    "erp/products": {
        "table": "SatProductDetails",
        "source": "ERP",
        "parent": {
            "type": "hub",
            "table": "HubProduct",
            "hash_column": "product_hk",
            "keys": [
                ("product_id", "HubProduct", "product_id", "product_hk", "product_hk"),
            ],
        },
        "attributes": [
            "sku",
            "product_name",
            "category",
            "unit_weight",
        ],
    },
    "wms/warehouses": {
        "table": "SatWarehouseDetails",
        "source": "WMS",
        "parent": {
            "type": "hub",
            "table": "HubWarehouse",
            "hash_column": "warehouse_hk",
            "keys": [
                (
                    "warehouse_id",
                    "HubWarehouse",
                    "warehouse_id",
                    "warehouse_hk",
                    "warehouse_hk",
                ),
            ],
        },
        "attributes": [
            "warehouse_name",
            "country",
            "city",
            "capacity",
        ],
    },
    "tms/carriers": {
        "table": "SatCarrierDetails",
        "source": "TMS",
        "parent": {
            "type": "hub",
            "table": "HubCarrier",
            "hash_column": "carrier_hk",
            "keys": [
                ("carrier_id", "HubCarrier", "carrier_id", "carrier_hk", "carrier_hk"),
            ],
        },
        "attributes": [
            "carrier_name",
            "contact_email",
            "country",
        ],
    },
    "tms/shipments": {
        "table": "SatShipmentDetails",
        "source": "TMS",
        "parent": {
            "type": "hub",
            "table": "HubShipment",
            "hash_column": "shipment_hk",
            "keys": [
                (
                    "shipment_id",
                    "HubShipment",
                    "shipment_id",
                    "shipment_hk",
                    "shipment_hk",
                ),
            ],
        },
        "attributes": [
            "shipment_status",
            "shipment_date",
            "delivery_date",
            "shipping_cost",
        ],
    },
    "tms/shipment_items": {
        "table": "SatShipmentItemDetails",
        "source": "TMS",
        "parent": {
            "type": "hub",
            "table": "HubShipmentItem",
            "hash_column": "shipment_item_hk",
            "keys": [
                (
                    "shipment_item_id",
                    "HubShipmentItem",
                    "shipment_item_id",
                    "shipment_item_hk",
                    "shipment_item_hk",
                ),
            ],
        },
        "attributes": [
            "quantity",
            "unit_price",
        ],
    },
    "tms/shipment_events": {
        "table": "SatShipmentEventDetails",
        "source": "TMS",
        "parent": {
            "type": "hub",
            "table": "HubShipmentEvent",
            "hash_column": "shipment_event_hk",
            "keys": [
                (
                    "event_id",
                    "HubShipmentEvent",
                    "event_id",
                    "shipment_event_hk",
                    "shipment_event_hk",
                ),
            ],
        },
        "attributes": [
            "event_type",
            "event_timestamp",
            "location",
            "event_description",
        ],
    },
    "erp/product_suppliers": {
        "table": "SatProductSupplierDetails",
        "source": "ERP",
        "parent": {
            "type": "link",
            "table": "LinkProductSupplier",
            "hash_column": "product_supplier_hk",
            "keys": [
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
        "attributes": [
            "supplier_price",
        ],
    },
    "wms/inventory": {
        "table": "SatInventoryDetails",
        "source": "WMS",
        "parent": {
            "type": "link",
            "table": "LinkInventory",
            "hash_column": "inventory_hk",
            "keys": [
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
        "attributes": [
            "stock_quantity",
            "reserved_quantity",
        ],
    },
}


def to_db_value(value):
    """Convert Pandas and NumPy values into pyodbc-compatible values."""

    if pd.isna(value):
        return None

    if hasattr(value, "to_pydatetime"):
        return value.to_pydatetime()

    if hasattr(value, "item"):
        return value.item()

    return value


def get_hub_lookup(
    connection,
    table,
    business_key_column,
    hash_column,
):
    """Retrieve business key to Hub hash key mappings."""

    sql = f"""
        SELECT {business_key_column}, {hash_column}
        FROM dv.{table};
    """

    with connection.cursor() as cursor:
        rows = cursor.execute(sql).fetchall()

    return {str(row[0]): bytes(row[1]) for row in rows}


def get_parent_lookup(connection, parent_config):
    """Build the business relationship to parent hash-key mapping."""

    key_configs = parent_config["keys"]
    hub_lookups = {}

    for (
        _source_column,
        hub_table,
        business_key_column,
        hub_hash_column,
        _parent_fk_column,
    ) in key_configs:
        lookup_name = f"{hub_table}.{business_key_column}"

        if lookup_name not in hub_lookups:
            hub_lookups[lookup_name] = get_hub_lookup(
                connection,
                hub_table,
                business_key_column,
                hub_hash_column,
            )

    if parent_config["type"] == "hub":
        return {
            "hubs": hub_lookups,
            "parent": None,
        }

    parent_table = parent_config["table"]
    parent_hash_column = parent_config["hash_column"]

    fk_columns = [key_config[4] for key_config in key_configs]

    sql = f"""
        SELECT
            {parent_hash_column},
            {", ".join(fk_columns)}
        FROM dv.{parent_table};
    """

    with connection.cursor() as cursor:
        rows = cursor.execute(sql).fetchall()

    parent_lookup = {}

    for row in rows:
        relationship_key = tuple(bytes(value) for value in row[1:])

        parent_lookup[relationship_key] = bytes(row[0])

    return {
        "hubs": hub_lookups,
        "parent": parent_lookup,
    }


def resolve_parent_hash(
    row,
    parent_config,
    parent_lookup,
):
    """Resolve the parent Hub or Link hash key for a source row."""

    key_configs = parent_config["keys"]
    hub_lookups = parent_lookup["hubs"]

    hub_hashes = []

    for key_config in key_configs:
        (
            source_column,
            hub_table,
            business_key_column,
            _hub_hash_column,
            _parent_fk_column,
        ) = key_config

        lookup_name = f"{hub_table}.{business_key_column}"
        business_key = str(row[source_column])

        hub_hash = hub_lookups[lookup_name].get(business_key)

        if hub_hash is None:
            raise ValueError(
                f"Hub record not found: "
                f"{hub_table}.{business_key_column}={business_key}"
            )

        hub_hashes.append(hub_hash)

    if parent_config["type"] == "hub":
        return hub_hashes[0]

    relationship_key = tuple(hub_hashes)
    link_lookup = parent_lookup["parent"]

    parent_hash = link_lookup.get(relationship_key)

    if parent_hash is None:
        raise ValueError(f"Link relationship not found: {parent_config['table']}")

    return parent_hash

    """Resolve the parent Hub or Link hash key for a source row."""

    key_configs = parent_config["keys"]

    hub_lookups = parent_lookup if parent_config["type"] == "hub" else parent_lookup[0]

    hub_hashes = []

    for key_config in key_configs:
        (
            source_column,
            hub_table,
            business_key_column,
            hub_hash_column,
            parent_fk_column,
        ) = key_config

        lookup_name = f"{hub_table}.{business_key_column}"

        business_key = str(row[source_column])

        hub_hash = hub_lookups[lookup_name].get(business_key)

        if hub_hash is None:
            raise ValueError(
                f"Hub record not found: "
                f"{hub_table}.{business_key_column}={business_key}"
            )

        hub_hashes.append(hub_hash)

    if parent_config["type"] == "hub":
        return hub_hashes[0]

    relationship_key = tuple(hub_hashes)
    link_lookup = parent_lookup[1]

    parent_hash = link_lookup.get(relationship_key)

    if parent_hash is None:
        raise ValueError(f"Link relationship not found: {parent_config['table']}")

    return parent_hash


def get_latest_hashdiffs(connection, table, hash_column):
    """Retrieve the latest hashdiff for every parent record."""

    sql = f"""
        WITH LatestVersions AS (
            SELECT
                {hash_column},
                hashdiff,
                ROW_NUMBER() OVER (
                    PARTITION BY {hash_column}
                    ORDER BY load_datetime DESC
                ) AS row_number
            FROM dv.{table}
        )
        SELECT {hash_column}, hashdiff
        FROM LatestVersions
        WHERE row_number = 1;
    """

    with connection.cursor() as cursor:
        rows = cursor.execute(sql).fetchall()

    return {bytes(row[0]): bytes(row[1]) for row in rows}


def load_satellite(connection, df, config):
    """Insert new Satellite versions when descriptive attributes change."""

    table = config["table"]
    parent_config = config["parent"]
    hash_column = parent_config["hash_column"]
    attributes = config["attributes"]

    required_columns = [
        key_config[0] for key_config in parent_config["keys"]
    ] + attributes

    missing_columns = [
        column for column in required_columns if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"{table}: missing columns {missing_columns}")

    parent_lookup = get_parent_lookup(
        connection,
        parent_config,
    )

    latest_hashdiffs = get_latest_hashdiffs(
        connection,
        table,
        hash_column,
    )

    load_datetime = datetime.now(timezone.utc).replace(tzinfo=None)

    attribute_columns = ", ".join(attributes)
    placeholders = ", ".join("?" for _ in range(len(attributes)))

    sql = f"""
        INSERT INTO dv.{table} (
            {hash_column},
            hashdiff,
            {attribute_columns},
            load_datetime,
            record_source
        )
        VALUES (
            ?,
            ?,
            {placeholders},
            ?,
            ?
        );
    """

    inserted = 0

    with connection.cursor() as cursor:
        for _, row in df.iterrows():
            parent_hash = resolve_parent_hash(
                row,
                parent_config,
                parent_lookup,
            )

            attribute_values = {
                column: to_db_value(row[column]) for column in attributes
            }

            hashdiff = generate_hashdiff(attribute_values)

            if latest_hashdiffs.get(parent_hash) == hashdiff:
                continue

            values = [
                parent_hash,
                hashdiff,
                *attribute_values.values(),
                load_datetime,
                config["source"],
            ]

            cursor.execute(sql, *values)

            latest_hashdiffs[parent_hash] = hashdiff
            inserted += 1

    connection.commit()

    return inserted


def main():
    load_dotenv(ROOT / ".env")

    connection_string = os.getenv("SQLSERVER_CONNECTION_STRING")

    if not connection_string:
        raise RuntimeError("SQLSERVER_CONNECTION_STRING is missing from .env")

    print("\nSTARTING DATA VAULT SATELLITE LOADING\n")

    total_inserted = 0

    with pyodbc.connect(connection_string) as connection:
        for dataset, config in SATELLITE_CONFIG.items():
            file_path = SILVER_DIR / f"{dataset}.parquet"

            if not file_path.exists():
                raise FileNotFoundError(f"Silver dataset not found: {file_path}")

            df = pd.read_parquet(file_path)

            inserted = load_satellite(
                connection,
                df,
                config,
            )

            total_inserted += inserted

            print(
                f"{config['table']}: "
                f"{inserted} new versions "
                f"from {len(df)} source records"
            )

    print("\nDATA VAULT SATELLITE LOADING COMPLETED")
    print(f"Total new Satellite versions: {total_inserted}")


if __name__ == "__main__":
    main()
