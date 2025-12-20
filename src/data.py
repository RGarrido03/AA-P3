"""Data loading utilities for processing CSV files."""

import polars as pl


def load_data(file_path: str) -> list[int]:
    """Load CSV file and extract release_year column.

    Args:
        file_path: Path to the CSV file

    Returns:
        List of release year strings (as strings to handle any format)

    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If the file cannot be parsed or release_year column is missing
    """
    try:
        df = pl.read_csv(file_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except Exception as e:
        raise ValueError(f"Error reading CSV file: {e}")

    if "release_year" not in df.columns:
        raise ValueError("Column 'release_year' not found in CSV file")

    return df["release_year"].cast(pl.UInt16).drop_nulls().drop_nans().to_list()
