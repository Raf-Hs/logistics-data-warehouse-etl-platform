import pandas as pd

from transformations.incremental.engine import (
    apply_incremental_batch,
    process_incremental_batch,
)


def test_first_load_inserts_all_records():

    incoming = pd.DataFrame(
        {
            "shipment_id": [1, 2, 3],
            "shipping_cost": [100, 200, 300],
        }
    )

    current = pd.DataFrame()

    result = apply_incremental_batch(
        incoming,
        current,
        "shipment_id",
    )

    assert result["inserted"] == 3
    assert result["updated"] == 0
    assert len(result["current"]) == 3
    assert result["history"].empty


def test_unchanged_records_are_not_updated():

    incoming = pd.DataFrame(
        {
            "shipment_id": [1, 2],
            "shipping_cost": [100, 200],
        }
    )

    initial = apply_incremental_batch(
        incoming,
        pd.DataFrame(),
        "shipment_id",
    )

    second = apply_incremental_batch(
        incoming,
        initial["current"],
        "shipment_id",
    )

    assert second["inserted"] == 0
    assert second["updated"] == 0
    assert second["unchanged"] == 2


def test_new_records_are_detected():

    current = pd.DataFrame(
        {
            "shipment_id": [1, 2],
            "shipping_cost": [100, 200],
        }
    )

    incoming = pd.DataFrame(
        {
            "shipment_id": [1, 2, 3],
            "shipping_cost": [100, 200, 300],
        }
    )

    result = process_incremental_batch(
        incoming,
        current,
        "shipment_id",
    )

    assert len(result["new"]) == 1
    assert result["new"]["shipment_id"].iloc[0] == 3


def test_modified_records_are_detected():

    current = pd.DataFrame(
        {
            "shipment_id": [1, 2],
            "shipping_cost": [100, 200],
        }
    )

    incoming = pd.DataFrame(
        {
            "shipment_id": [1, 2],
            "shipping_cost": [100, 350],
        }
    )

    result = process_incremental_batch(
        incoming,
        current,
        "shipment_id",
    )

    assert len(result["updated"]) == 1
    assert result["updated"]["shipment_id"].iloc[0] == 2


def test_updated_records_preserve_history():

    original = pd.DataFrame(
        {
            "shipment_id": [1],
            "shipping_cost": [100],
        }
    )

    first = apply_incremental_batch(
        original,
        pd.DataFrame(),
        "shipment_id",
    )

    modified = pd.DataFrame(
        {
            "shipment_id": [1],
            "shipping_cost": [350],
        }
    )

    second = apply_incremental_batch(
        modified,
        first["current"],
        "shipment_id",
    )

    assert second["updated"] == 1
    assert len(second["history"]) == 1

    historical = second["history"].iloc[0]

    assert historical["shipping_cost"] == 100
    assert historical["_is_current"] == False

    assert second["current"].iloc[0]["shipping_cost"] == 350


def test_duplicate_business_keys_are_rejected():

    incoming = pd.DataFrame(
        {
            "shipment_id": [1, 1],
            "shipping_cost": [100, 200],
        }
    )

    try:
        process_incremental_batch(
            incoming,
            pd.DataFrame(),
            "shipment_id",
        )
    except ValueError:
        return

    raise AssertionError("Duplicate keys should be rejected")
