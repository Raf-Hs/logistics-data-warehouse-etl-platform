
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

customers = pd.read_csv(BASE_DIR / "erp/customers.csv")
products = pd.read_csv(BASE_DIR / "erp/products.csv")
warehouses = pd.read_csv(BASE_DIR / "wms/warehouses.csv")
inventory = pd.read_csv(BASE_DIR / "wms/inventory.csv")
shipments = pd.read_json(BASE_DIR / "tms/shipments.json")
items = pd.read_csv(BASE_DIR / "tms/shipment_items.csv")
events = pd.read_json(BASE_DIR / "tms/shipment_events.json")

checks = {
    "Customers not empty": len(customers) > 0,
    "Products not empty": len(products) > 0,
    "Warehouses not empty": len(warehouses) > 0,
    "Shipments not empty": len(shipments) > 0,

    "Unique customer IDs":
        customers["customer_id"].is_unique,

    "Unique product IDs":
        products["product_id"].is_unique,

    "Unique shipment IDs":
        shipments["shipment_id"].is_unique,

    "Valid shipment customers":
        shipments["customer_id"].isin(
            customers["customer_id"]
        ).all(),

    "Valid shipment items":
        items["shipment_id"].isin(
            shipments["shipment_id"]
        ).all(),

    "Valid shipment products":
        items["product_id"].isin(
            products["product_id"]
        ).all(),

    "Valid inventory products":
        inventory["product_id"].isin(
            products["product_id"]
        ).all(),

    "Valid inventory warehouses":
        inventory["warehouse_id"].isin(
            warehouses["warehouse_id"]
        ).all(),

    "Positive shipment quantities":
        (items["quantity"] > 0).all(),

    "Non-negative shipping costs":
        (shipments["shipping_cost"] >= 0).all(),

    "Valid shipment dates":
        (
            shipments["delivery_date"].isna()
            | (
                shipments["delivery_date"]
                >= shipments["shipment_date"]
            )
        ).all(),

    "Valid inventory reservations":
        (
            (inventory["reserved_quantity"] >= 0)
            & (
                inventory["reserved_quantity"]
                <= inventory["stock_quantity"]
            )
        ).all(),

    "Valid shipment event references":
        events["shipment_id"].isin(
            shipments["shipment_id"]
        ).all(),
}

print("\nDATA QUALITY REPORT\n")

for name, result in checks.items():
    status = "PASS" if result else "FAIL"
    print(f"[{status}] {name}")

print(f"\nTotal checks: {len(checks)}")
print(f"Passed: {sum(checks.values())}")
print(f"Failed: {len(checks) - sum(checks.values())}")

if not all(checks.values()):
    raise SystemExit("Data quality validation failed.")

print("\nAll validations passed.")
