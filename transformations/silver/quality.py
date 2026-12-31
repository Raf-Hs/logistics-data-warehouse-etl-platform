
import pandas as pd


def validate_columns(
    df: pd.DataFrame,
    required_columns: list[str],
) -> None:
    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )


def split_valid_records(
    df: pd.DataFrame,
    required_columns: list[str],
    primary_key: str,
    positive_columns: list[str] | None = None,
    non_negative_columns: list[str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:

    validate_columns(df, required_columns + [primary_key])

    positive_columns = positive_columns or []
    non_negative_columns = non_negative_columns or []

    result = df.copy()

    reasons = pd.Series(
        "",
        index=result.index,
        dtype="string",
    )

    def add_reason(mask, message):
        nonlocal reasons

        reasons.loc[mask] = reasons.loc[mask].apply(
            lambda current: (
                f"{current}; {message}"
                if current
                else message
            )
        )

    # Required fields
    for column in required_columns:
        add_reason(
            result[column].isna(),
            f"NULL_REQUIRED_FIELD:{column}",
        )

    # Duplicate primary keys
    duplicates = result[primary_key].duplicated(
        keep="first"
    )

    add_reason(
        duplicates,
        f"DUPLICATE_PRIMARY_KEY:{primary_key}",
    )

    # Positive numeric values
    for column in positive_columns:
        values = pd.to_numeric(
            result[column],
            errors="coerce",
        )

        add_reason(
            values.notna() & (values <= 0),
            f"INVALID_POSITIVE_VALUE:{column}",
        )

        add_reason(
            result[column].notna() & values.isna(),
            f"INVALID_NUMERIC_VALUE:{column}",
        )

    # Non-negative numeric values
    for column in non_negative_columns:
        values = pd.to_numeric(
            result[column],
            errors="coerce",
        )

        add_reason(
            values.notna() & (values < 0),
            f"NEGATIVE_VALUE:{column}",
        )

        add_reason(
            result[column].notna() & values.isna(),
            f"INVALID_NUMERIC_VALUE:{column}",
        )

    valid_mask = reasons.eq("")

    valid_records = result.loc[valid_mask].copy()

    quarantined_records = result.loc[
        ~valid_mask
    ].copy()

    quarantined_records["_quality_errors"] = (
        reasons.loc[~valid_mask]
    )

    return valid_records, quarantined_records


def validate_foreign_key(
    df: pd.DataFrame,
    column: str,
    reference_df: pd.DataFrame,
    reference_column: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:

    valid_mask = df[column].isin(
        reference_df[reference_column]
    )

    valid = df.loc[valid_mask].copy()

    invalid = df.loc[~valid_mask].copy()

    invalid["_quality_errors"] = (
        f"INVALID_FOREIGN_KEY:{column}"
    )

    return valid, invalid
