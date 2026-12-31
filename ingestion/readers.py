
from pathlib import Path

import pandas as pd


SUPPORTED_FORMATS = {".csv", ".json"}


def read_source_file(file_path: Path) -> pd.DataFrame:
    """
    Read a CSV or JSON source file.

    Returns:
        pd.DataFrame: Loaded source data.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Source file not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if extension == ".csv":
        df = pd.read_csv(file_path, encoding="utf-8-sig")

    elif extension == ".json":
        df = pd.read_json(file_path)

    if df.empty:
        raise ValueError(
            f"Source file contains no records: {file_path}"
        )

    return df


def validate_dataframe(df: pd.DataFrame) -> None:
    """
    Perform basic structural validation.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if df.empty:
        raise ValueError("DataFrame is empty")

    if df.columns.duplicated().any():
        raise ValueError("Duplicate column names detected")

    if any(not isinstance(column, str) for column in df.columns):
        raise ValueError("All column names must be strings")
