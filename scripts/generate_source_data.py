import random
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

# =============================================
# CONFIGURATION
# =============================================

fake = Faker("en_US")
random.seed(42)
np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

ERP_DIR = BASE_DIR / "erp"
WMS_DIR = BASE_DIR / "wms"
TMS_DIR = BASE_DIR / "tms"

for directory in [ERP_DIR, WMS_DIR, TMS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

COUNTRIES = [
    "United States",
    "Mexico",
    "Canada",
    "Germany",
    "United Kingdom",
    "Brazil",
]

CATEGORIES = [
    "Electronics",
    "Automotive",
    "Food",
    "Industrial",
    "Healthcare",
    "Textiles",
]

STATUSES = [
    "Pending",
    "In Transit",
    "Delivered",
    "Cancelled",
]

EVENT_TYPES = [
    "Shipment Created",
    "Picked Up",
    "In Transit",
    "Arrived at Facility",
    "Out for Delivery",
    "Delivered",
]


# =============================================
# HELPER FUNCTIONS
# =============================================


def save_csv(data, directory, filename):
    df = pd.DataFrame(data)
    df.to_csv(directory / filename, index=False)
    print(f"Generated {filename}: {len(df)} records")


def save_json(data, directory, filename):
    df = pd.DataFrame(data)
    df.to_json(
        directory / filename,
        orient="records",
        indent=4,
        date_format="iso",
    )
    print(f"Generated {filename}: {len(df)} records")


def random_country():
    return random.choice(COUNTRIES)


# =============================================
# ERP DATA GENERATION
# =============================================


def generate_customers(count=100):
    customers = []

    for customer_id in range(1, count + 1):
        customers.append(
            {
                "customer_id": customer_id,
                "customer_name": fake.company(),
                "email": fake.company_email(),
                "phone": fake.phone_number()[:30],
                "country": random_country(),
                "city": fake.city(),
            }
        )

    return customers


def generate_suppliers(count=30):
    suppliers = []

    for supplier_id in range(1, count + 1):
        suppliers.append(
            {
                "supplier_id": supplier_id,
                "supplier_name": fake.company(),
                "country": random_country(),
                "contact_email": fake.company_email(),
            }
        )

    return suppliers


def generate_products(count=200):
    products = []

    for product_id in range(1, count + 1):
        products.append(
            {
                "product_id": product_id,
                "sku": f"SKU-{product_id:05d}",
                "product_name": fake.catch_phrase(),
                "category": random.choice(CATEGORIES),
                "unit_weight": round(random.uniform(0.1, 50), 3),
            }
        )

    return products


def generate_product_suppliers(products, suppliers):
    combinations = set()
    result = []

    while len(result) < 300:
        product_id = random.choice(products)["product_id"]
        supplier_id = random.choice(suppliers)["supplier_id"]

        if (product_id, supplier_id) in combinations:
            continue

        combinations.add((product_id, supplier_id))

        result.append(
            {
                "product_supplier_id": len(result) + 1,
                "product_id": product_id,
                "supplier_id": supplier_id,
                "supplier_price": round(random.uniform(5, 500), 2),
            }
        )

    return result


# =============================================
# WMS DATA GENERATION
# =============================================


def generate_warehouses(count=10):
    warehouses = []

    for warehouse_id in range(1, count + 1):
        warehouses.append(
            {
                "warehouse_id": warehouse_id,
                "warehouse_name": f"Warehouse {warehouse_id}",
                "country": random_country(),
                "city": fake.city(),
                "capacity": random.randint(5000, 50000),
            }
        )

    return warehouses


def generate_inventory(products, warehouses, count=1000):
    combinations = set()
    inventory = []

    while len(inventory) < count:
        product_id = random.choice(products)["product_id"]
        warehouse_id = random.choice(warehouses)["warehouse_id"]

        if (warehouse_id, product_id) in combinations:
            continue

        combinations.add((warehouse_id, product_id))

        stock = random.randint(50, 2000)
        reserved = random.randint(0, stock)

        inventory.append(
            {
                "inventory_id": len(inventory) + 1,
                "warehouse_id": warehouse_id,
                "product_id": product_id,
                "stock_quantity": stock,
                "reserved_quantity": reserved,
            }
        )

    return inventory


# =============================================
# TMS DATA GENERATION
# =============================================


def generate_carriers(count=15):
    carriers = []

    for carrier_id in range(1, count + 1):
        carriers.append(
            {
                "carrier_id": carrier_id,
                "carrier_name": f"{fake.company()} Logistics",
                "contact_email": fake.company_email(),
                "country": random_country(),
            }
        )

    return carriers


def generate_shipments(
    customers,
    carriers,
    warehouses,
    count=1000,
):
    shipments = []

    for shipment_id in range(1, count + 1):
        shipment_date = fake.date_time_between(
            start_date="-180d",
            end_date="-2d",
        )

        status = random.choices(
            STATUSES,
            weights=[10, 25, 55, 10],
            k=1,
        )[0]

        delivery_date = None

        if status == "Delivered":
            delivery_date = shipment_date + timedelta(days=random.randint(1, 14))

        origin = random.choice(warehouses)["warehouse_id"]

        destination = random.choice(warehouses)["warehouse_id"]

        while destination == origin:
            destination = random.choice(warehouses)["warehouse_id"]

        shipments.append(
            {
                "shipment_id": shipment_id,
                "customer_id": random.choice(customers)["customer_id"],
                "carrier_id": random.choice(carriers)["carrier_id"],
                "origin_warehouse_id": origin,
                "destination_warehouse_id": destination,
                "shipment_status": status,
                "shipment_date": shipment_date,
                "delivery_date": delivery_date,
                "shipping_cost": round(random.uniform(50, 2500), 2),
            }
        )

    return shipments


def generate_shipment_items(shipments, products):
    items = []

    for shipment in shipments:
        selected_products = random.sample(
            products,
            random.randint(1, 4),
        )

        for product in selected_products:
            items.append(
                {
                    "shipment_item_id": len(items) + 1,
                    "shipment_id": shipment["shipment_id"],
                    "product_id": product["product_id"],
                    "quantity": random.randint(1, 100),
                    "unit_price": round(random.uniform(10, 1000), 2),
                }
            )

    return items


def generate_shipment_events(shipments):
    events = []

    for shipment in shipments:
        event_count = random.randint(2, 5)

        shipment_date = shipment["shipment_date"]

        event_types = EVENT_TYPES[:event_count]

        if shipment["shipment_status"] == "Delivered":
            event_types[-1] = "Delivered"

        elif shipment["shipment_status"] == "Cancelled":
            event_types[-1] = "Cancelled"

        for event_type in event_types:
            event_timestamp = shipment_date + timedelta(
                hours=random.randint(1, 24 * 14)
            )

            events.append(
                {
                    "event_id": len(events) + 1,
                    "shipment_id": shipment["shipment_id"],
                    "event_type": event_type,
                    "event_timestamp": event_timestamp,
                    "location": fake.city(),
                    "event_description": f"Shipment event: {event_type}",
                }
            )

    return events


# =============================================
# MAIN EXECUTION
# =============================================


def main():
    print("\nGenerating logistics source datasets...\n")

    # ERP
    customers = generate_customers()
    suppliers = generate_suppliers()
    products = generate_products()
    product_suppliers = generate_product_suppliers(
        products,
        suppliers,
    )

    save_csv(customers, ERP_DIR, "customers.csv")
    save_csv(suppliers, ERP_DIR, "suppliers.csv")
    save_csv(products, ERP_DIR, "products.csv")
    save_csv(product_suppliers, ERP_DIR, "product_suppliers.csv")

    # WMS
    warehouses = generate_warehouses()
    inventory = generate_inventory(products, warehouses)

    save_csv(warehouses, WMS_DIR, "warehouses.csv")
    save_csv(inventory, WMS_DIR, "inventory.csv")

    # TMS
    carriers = generate_carriers()
    shipments = generate_shipments(
        customers,
        carriers,
        warehouses,
    )

    shipment_items = generate_shipment_items(
        shipments,
        products,
    )

    shipment_events = generate_shipment_events(shipments)

    save_csv(carriers, TMS_DIR, "carriers.csv")
    save_json(shipments, TMS_DIR, "shipments.json")
    save_csv(shipment_items, TMS_DIR, "shipment_items.csv")
    save_json(shipment_events, TMS_DIR, "shipment_events.json")

    print("\nDataset generation completed successfully.")

    print("\nTotal records:")

    total = (
        len(customers)
        + len(suppliers)
        + len(products)
        + len(product_suppliers)
        + len(warehouses)
        + len(inventory)
        + len(carriers)
        + len(shipments)
        + len(shipment_items)
        + len(shipment_events)
    )

    print(f"Total: {total:,}")


if __name__ == "__main__":
    main()
