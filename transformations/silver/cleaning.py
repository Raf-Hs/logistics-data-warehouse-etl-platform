
import pandas as pd


def normalize_strings(df: pd.DataFrame) -> pd.DataFrame:
    """
    Trim whitespace and normalize empty strings.
    """

    result = df.copy()

    string_columns = result.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in string_columns:
        result[column] = (
            result[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    return result


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize column names to lowercase snake_case.
    """

    result = df.copy()

    result.columns = [
        column.strip().lower().replace(" ", "_")
        for column in result.columns
    ]

    return result
