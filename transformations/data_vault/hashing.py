import hashlib
import json
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Mapping

import pandas as pd


def normalize_value(value: Any) -> Any:
    """Normalize values before hashing to ensure consistent results."""

    if value is None:
        return None

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return format(value, "f")

    if hasattr(value, "item"):
        value = value.item()

    if pd.isna(value):
        return None

    if isinstance(value, float):
        return format(value, ".15g")

    if isinstance(value, str):
        return value.strip()

    if isinstance(value, (int, bool)):
        return value

    return str(value)


def _sha256(payload: Any) -> bytes:
    """Return a 32-byte SHA-256 digest."""

    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    return hashlib.sha256(serialized.encode("utf-8")).digest()


def generate_hash_key(*components: Any) -> bytes:
    """
    Generate a deterministic hash key.

    Examples:
        Hub: source_system + business_key
        Link: parent Hub hash keys + source_system
    """

    if not components:
        raise ValueError("At least one component is required")

    normalized = [normalize_value(value) for value in components]

    if any(value is None for value in normalized):
        raise ValueError("Hash key components cannot be null")

    return _sha256(normalized)


def generate_hashdiff(attributes: Mapping[str, Any]) -> bytes:
    """
    Generate a hashdiff from descriptive attributes.

    Attribute names are sorted during serialization.
    """

    if not attributes:
        raise ValueError("At least one attribute is required")

    normalized = {key: normalize_value(value) for key, value in attributes.items()}

    return _sha256(normalized)


def hash_to_hex(value: bytes) -> str:
    """Convert a binary hash into a hexadecimal string."""

    return value.hex()
