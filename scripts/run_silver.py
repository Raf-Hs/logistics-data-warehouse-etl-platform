
from pathlib import Path

import pandas as pd

from transformations.silver.cleaning import (
    normalize_strings,
)
from transformations.silver.quality import (
    split_valid_records,
    validate_foreign_key,
)


ROOT = Path(__file__).resolve().parents[1]

BRONZE_DIR = ROOT / "data" / "bronze"
SILVER_DIR = ROOT / "data" / "silver"
QUARANTINE_DIR = ROOT / "data" / "quarantine"


# Dataset configuration:
# required columns, primary key, positive values, non-negative values.

CONFIG = {
    "erp/customers": {
        "required": ["customer_id", "customer_name"],
        "pk": "customer_id",
    },
    "erp/suppliers": {
        "required": ["supplier_id", "supplier_name"],
        "pk": "supplier_id",
    },
    "erp/products": {
        "required": ["product_id", "sku", "product_name"],
        "pk": "product_id",
        "non_negative": ["unit_weight"],
    },
    "erp/product_suppliers": {
        "required": [
            "product_supplier_id",
            "product_id",
            "supplier_id",
        ],
        "pk": "product_supplier_id",
        "non_negative": ["supplier_price"],
    },
    "wms/warehouses": {
        "required": ["warehouse_id", "warehouse_name"],
        "pk": "warehouse_id",
        "non_negative": ["capacity"],
    },
    "wms/inventory": {
        "required": [
            "inventory_id",
            "warehouse_id",
            "product_id",
            "stock_quantity",
            "reserved_quantity",
        ],
        "pk": "inventory_id",
        "non_negative": [
            "stock_quantity",
            "reserved_quantity",
        ],
    },
    "tms/carriers": {
        "required": ["carrier_id", "carrier_name"],
        "pk": "carrier_id",
    },
    "tms/shipments": {
        "required": [
            "shipment_id",
            "customer_id",
            "carrier_id",
            "origin_warehouse_id",
            "destination_warehouse_id",
            "shipment_status",
            "shipment_date",
            "shipping_cost",
        ],
        "pk": "shipment_id",
        "non_negative": ["shipping_cost"],
    },
    "tms/shipment_items": {
        "required": [
            "shipment_item_id",
            "shipment_id",
            "product_id",
            "quantity",
        ],
        "pk": "shipment_item_id",
        "positive": ["quantity"],
        "non_negative": ["unit_price"],
    },
    "tms/shipment_events": {
        "required": [
            "event_id",
            "shipment_id",
            "event_type",
            "event_timestamp",
        ],
        "pk": "event_id",
    },
}


FOREIGN_KEYS = {
    "erp/product_suppliers": [
        ("product_id", "erp/products", "product_id"),
        ("supplier_id", "erp/suppliers", "supplier_id"),
    ],
    "wms/inventory": [
        ("product_id", "erp/products", "product_id"),
        ("warehouse_id", "wms/warehouses", "warehouse_id"),
    ],
    "tms/shipments": [
        ("customer_id", "erp/customers", "customer_id"),
        ("carrier_id", "tms/carriers", "carrier_id"),
        (
            "origin_warehouse_id",
            "wms/warehouses",
            "warehouse_id",
        ),
        (
            "destination_warehouse_id",
            "wms/warehouses",
            "warehouse_id",
        ),
    ],
    "tms/shipment_items": [
        ("shipment_id", "tms/shipments", "shipment_id"),
        ("product_id", "erp/products", "product_id"),
    ],
    "tms/shipment_events": [
        ("shipment_id", "tms/shipments", "shipment_id"),
    ],
}


def main():

    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)

    valid_data = {}
    quarantine_data = {}

    print("\nSTARTING SILVER TRANSFORMATION\n")

    # 1. Read and perform basic quality validation.

    for dataset, config in CONFIG.items():

        source = BRONZE_DIR / f"{dataset}.parquet"

        if not source.exists():
            raise FileNotFoundError(
                f"Bronze dataset not found: {source}"
            )

        df = pd.read_parquet(source)

        df = normalize_strings(df)

        valid, invalid = split_valid_records(
            df=df,
            required_columns=config["required"],
            primary_key=config["pk"],
            positive_columns=config.get("positive"),
            non_negative_columns=config.get("non_negative"),
        )

        valid_data[dataset] = valid
        quarantine_data[dataset] = invalid

        print(
            f"{dataset}: "
            f"{len(valid)} valid, "
            f"{len(invalid)} quarantined"
        )

    # 2. Referential integrity validation.

    for dataset, relationships in FOREIGN_KEYS.items():

        for column, reference, reference_column in relationships:

            valid, invalid = validate_foreign_key(
                valid_data[dataset],
                column,
                valid_data[reference],
                reference_column,
            )

            valid_data[dataset] = valid

            if not invalid.empty:

                quarantine_data[dataset] = pd.concat(
                    [
                        quarantine_data[dataset],
                        invalid,
                    ],
                    ignore_index=True,
                )

    # 3. Write Silver and Quarantine datasets.

    total_valid = 0
    total_quarantined = 0

    for dataset in CONFIG:

        valid = valid_data[dataset]
        invalid = quarantine_data[dataset]

        silver_file = SILVER_DIR / f"{dataset}.parquet"
        quarantine_file = (
            QUARANTINE_DIR / f"{dataset}.parquet"
        )

        silver_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        quarantine_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        valid.to_parquet(silver_file, index=False)

        if not invalid.empty:
            invalid.to_parquet(
                quarantine_file,
                index=False,
            )

        total_valid += len(valid)
        total_quarantined += len(invalid)

    print("\nSILVER TRANSFORMATION COMPLETED")
    print(f"Valid records: {total_valid}")
    print(f"Quarantined records: {total_quarantined}")


if __name__ == "__main__":
    main()
