import pandas as pd
import pytest

from transformations.silver.cleaning import normalize_strings
from transformations.silver.quality import (
    split_valid_records,
    validate_foreign_key,
)


def test_normalize_strings():
    df = pd.DataFrame({"name": [" Customer A ", " Product B "]})

    result = normalize_strings(df)

    assert result["name"].iloc[0] == "Customer A"
    assert result["name"].iloc[1] == "Product B"


def test_duplicate_primary_keys_are_quarantined():
    df = pd.DataFrame(
        {
            "customer_id": [1, 1, 2],
            "customer_name": ["A", "A", "B"],
        }
    )

    valid, invalid = split_valid_records(
        df,
        required_columns=["customer_id", "customer_name"],
        primary_key="customer_id",
    )

    assert len(valid) == 2
    assert len(invalid) == 1


def test_null_required_fields_are_quarantined():
    df = pd.DataFrame(
        {
            "customer_id": [1, 2],
            "customer_name": ["A", None],
        }
    )

    valid, invalid = split_valid_records(
        df,
        required_columns=["customer_id", "customer_name"],
        primary_key="customer_id",
    )

    assert len(valid) == 1
    assert len(invalid) == 1


def test_negative_values_are_quarantined():
    df = pd.DataFrame(
        {
            "product_id": [1, 2],
            "unit_weight": [10.5, -5.0],
        }
    )

    valid, invalid = split_valid_records(
        df,
        required_columns=["product_id"],
        primary_key="product_id",
        non_negative_columns=["unit_weight"],
    )

    assert len(valid) == 1
    assert len(invalid) == 1


def test_invalid_foreign_key_is_quarantined():
    df = pd.DataFrame({"customer_id": [1, 2, 3]})

    reference = pd.DataFrame({"customer_id": [1, 2]})

    valid, invalid = validate_foreign_key(
        df,
        "customer_id",
        reference,
        "customer_id",
    )

    assert len(valid) == 2
    assert len(invalid) == 1


def test_missing_columns_raise_error():
    df = pd.DataFrame({"customer_id": [1]})

    with pytest.raises(ValueError):
        split_valid_records(
            df,
            required_columns=["customer_id", "customer_name"],
            primary_key="customer_id",
        )
