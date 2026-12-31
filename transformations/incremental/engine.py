from datetime import datetime, timezone

import pandas as pd

TECHNICAL_COLUMNS = {
    "_ingested_at",
    "_source_file",
    "_batch_id",
    "_record_hash",
    "_change_type",
    "_valid_from",
    "_valid_to",
    "_is_current",
}


def calculate_record_hash(
    df: pd.DataFrame,
    business_key: str,
) -> pd.Series:
    """
    Generate deterministic hashes based on business attributes.
    """

    business_columns = sorted(
        column
        for column in df.columns
        if column not in TECHNICAL_COLUMNS and column != business_key
    )

    if not business_columns:
        raise ValueError("At least one business attribute is required")

    normalized = df[business_columns].copy()

    normalized = normalized.astype("string").fillna("<NULL>")

    return pd.util.hash_pandas_object(
        normalized,
        index=False,
        hash_key="0123456789123456",
    ).map(lambda value: f"{value:016x}")


def process_incremental_batch(
    incoming: pd.DataFrame,
    current: pd.DataFrame,
    business_key: str,
) -> dict:
    """
    Compare incoming records against current records.

    Returns new, updated and unchanged records.
    """

    incoming = incoming.copy()
    current = current.copy()

    if incoming.empty:
        raise ValueError("Incoming batch cannot be empty")

    if business_key not in incoming.columns:
        raise ValueError(f"Missing business key: {business_key}")

    if incoming[business_key].isna().any():
        raise ValueError("Business keys cannot be NULL")

    if incoming[business_key].duplicated().any():
        raise ValueError("Incoming batch contains duplicate business keys")

    if not current.empty:
        if business_key not in current.columns:
            raise ValueError(f"Current dataset missing key: {business_key}")

        if current[business_key].isna().any():
            raise ValueError("Current dataset contains NULL business keys")

        if current[business_key].duplicated().any():
            raise ValueError("Current dataset contains duplicate business keys")

    incoming["_record_hash"] = calculate_record_hash(
        incoming,
        business_key,
    )

    if current.empty:
        incoming["_change_type"] = "INSERT"

        return {
            "new": incoming,
            "updated": incoming.iloc[0:0].copy(),
            "unchanged": incoming.iloc[0:0].copy(),
        }

    if "_record_hash" not in current.columns:
        current["_record_hash"] = calculate_record_hash(
            current,
            business_key,
        )

    comparison = incoming.merge(
        current[[business_key, "_record_hash"]],
        on=business_key,
        how="left",
        suffixes=("_incoming", "_current"),
        indicator=True,
    )

    new_keys = comparison.loc[
        comparison["_merge"] == "left_only",
        business_key,
    ]

    matched = comparison[comparison["_merge"] == "both"]

    changed_keys = matched.loc[
        matched["_record_hash_incoming"] != matched["_record_hash_current"],
        business_key,
    ]

    unchanged_keys = matched.loc[
        matched["_record_hash_incoming"] == matched["_record_hash_current"],
        business_key,
    ]

    new_records = incoming[incoming[business_key].isin(new_keys)].copy()

    updated_records = incoming[incoming[business_key].isin(changed_keys)].copy()

    unchanged_records = incoming[incoming[business_key].isin(unchanged_keys)].copy()

    new_records["_change_type"] = "INSERT"
    updated_records["_change_type"] = "UPDATE"

    return {
        "new": new_records,
        "updated": updated_records,
        "unchanged": unchanged_records,
    }


def apply_incremental_batch(
    incoming: pd.DataFrame,
    current: pd.DataFrame,
    business_key: str,
) -> dict:

    changes = process_incremental_batch(
        incoming,
        current,
        business_key,
    )

    now = datetime.now(timezone.utc).isoformat()

    current = current.copy()

    # First load.
    if current.empty:
        initial = changes["new"].copy()

        initial["_valid_from"] = now
        initial["_valid_to"] = pd.NA
        initial["_is_current"] = True

        return {
            "current": initial,
            "history": initial.iloc[0:0].copy(),
            "inserted": len(initial),
            "updated": 0,
            "unchanged": 0,
        }

    # Ensure historical metadata exists.
    if "_valid_from" not in current.columns:
        current["_valid_from"] = now

    if "_valid_to" not in current.columns:
        current["_valid_to"] = pd.NA

    if "_is_current" not in current.columns:
        current["_is_current"] = True

    # Preserve previous versions.
    history = current[
        current[business_key].isin(changes["updated"][business_key])
        & current["_is_current"].fillna(False)
    ].copy()

    history["_valid_to"] = now
    history["_is_current"] = False

    # Insert new records.
    new_records = changes["new"].copy()

    new_records["_valid_from"] = now
    new_records["_valid_to"] = pd.NA
    new_records["_is_current"] = True

    # Update changed records.
    updated_records = changes["updated"].copy()

    updated_records["_valid_from"] = now
    updated_records["_valid_to"] = pd.NA
    updated_records["_is_current"] = True

    # Keep existing current records except updated ones.
    updated_keys = set(updated_records[business_key])

    unchanged_current = current[~current[business_key].isin(updated_keys)].copy()

    next_current = pd.concat(
        [
            unchanged_current,
            new_records,
            updated_records,
        ],
        ignore_index=True,
    )

    # Keep all previous historical records.
    previous_history = current[~current["_is_current"].fillna(False)].copy()

    all_history = pd.concat(
        [previous_history, history],
        ignore_index=True,
    )

    return {
        "current": next_current,
        "history": all_history,
        "inserted": len(new_records),
        "updated": len(updated_records),
        "unchanged": len(changes["unchanged"]),
    }
