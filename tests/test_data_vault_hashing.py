import pytest

from transformations.data_vault.hashing import (
    generate_hash_key,
    generate_hashdiff,
)


def test_hash_key_is_deterministic():
    first = generate_hash_key("ERP", "100")
    second = generate_hash_key("ERP", "100")

    assert first == second


def test_hash_key_changes_with_source():
    erp = generate_hash_key("ERP", "100")
    crm = generate_hash_key("CRM", "100")

    assert erp != crm


def test_hash_key_returns_32_bytes():
    result = generate_hash_key("ERP", "100")

    assert isinstance(result, bytes)
    assert len(result) == 32


def test_hashdiff_changes_when_attribute_changes():
    original = generate_hashdiff(
        {
            "customer_name": "John Smith",
            "city": "Queretaro",
        }
    )

    updated = generate_hashdiff(
        {
            "customer_name": "John Smith",
            "city": "Monterrey",
        }
    )

    assert original != updated


def test_hashdiff_is_independent_of_dictionary_order():
    first = generate_hashdiff(
        {
            "customer_name": "John Smith",
            "city": "Queretaro",
        }
    )

    second = generate_hashdiff(
        {
            "city": "Queretaro",
            "customer_name": "John Smith",
        }
    )

    assert first == second


def test_hash_key_rejects_null_components():
    with pytest.raises(ValueError):
        generate_hash_key("ERP", None)


def test_hashdiff_rejects_empty_attributes():
    with pytest.raises(ValueError):
        generate_hashdiff({})
