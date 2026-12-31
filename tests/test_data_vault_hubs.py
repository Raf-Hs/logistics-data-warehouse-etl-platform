import pandas as pd
import pytest

from transformations.data_vault.hub_loader import prepare_hub_records


def test_prepare_hub_records():
    df = pd.DataFrame(
        {
            "customer_id": [1, 2, 3],
        }
    )

    records = prepare_hub_records(
        df=df,
        key_column="customer_id",
        hash_column="customer_hk",
        record_source="ERP",
    )

    assert len(records) == 3
    assert records[0][1] == "1"
    assert len(records[0][0]) == 32


def test_hub_hashes_are_deterministic():
    df = pd.DataFrame({"customer_id": [100]})

    first = prepare_hub_records(df, "customer_id", "customer_hk", "ERP")

    second = prepare_hub_records(df, "customer_id", "customer_hk", "ERP")

    assert first[0][0] == second[0][0]


def test_duplicate_business_keys_are_rejected():
    df = pd.DataFrame({"customer_id": [1, 1]})

    with pytest.raises(ValueError):
        prepare_hub_records(df, "customer_id", "customer_hk", "ERP")


def test_null_business_keys_are_rejected():
    df = pd.DataFrame({"customer_id": [1, None]})

    with pytest.raises(ValueError):
        prepare_hub_records(df, "customer_id", "customer_hk", "ERP")
