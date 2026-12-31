import pandas as pd
import pytest

from ingestion.readers import (
    read_source_file,
    validate_dataframe,
)


def test_read_csv(tmp_path):
    file_path = tmp_path / "customers.csv"

    pd.DataFrame(
        {
            "customer_id": [1, 2],
            "customer_name": ["Customer A", "Customer B"],
        }
    ).to_csv(file_path, index=False)

    result = read_source_file(file_path)

    assert len(result) == 2
    assert "customer_id" in result.columns


def test_read_json(tmp_path):
    file_path = tmp_path / "shipments.json"

    pd.DataFrame(
        {
            "shipment_id": [1, 2],
            "shipping_cost": [100, 200],
        }
    ).to_json(file_path, orient="records")

    result = read_source_file(file_path)

    assert len(result) == 2


def test_empty_dataframe_fails():
    with pytest.raises(ValueError):
        validate_dataframe(pd.DataFrame())


def test_unsupported_format_fails(tmp_path):
    file_path = tmp_path / "data.txt"
    file_path.write_text("test")

    with pytest.raises(ValueError):
        read_source_file(file_path)


def test_missing_file_fails(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        read_source_file(file_path)
