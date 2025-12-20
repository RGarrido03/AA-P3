"""Data loading utilities for processing CSV files."""

import polars as pl


def load_data(file_path: str) -> pl.Series[pl.UInt16]:
    try:
        df = pl.read_csv(file_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except Exception as e:
        raise ValueError(f"Error reading CSV file: {e}")

    if "release_year" not in df.columns:
        raise ValueError("Column 'release_year' not found in CSV file")

    return df["release_year"].cast(pl.UInt16).drop_nulls().drop_nans()
