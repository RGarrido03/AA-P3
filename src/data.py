"""Data loading utilities for processing CSV files."""

import pandas as pd


def load_data(file_path: str) -> list[str]:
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
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except Exception as e:
        raise ValueError(f"Error reading CSV file: {e}")

    if "release_year" not in df.columns:
        raise ValueError("Column 'release_year' not found in CSV file")

    # Extract release_year column, convert to string, and filter out NaN/null values
    years = df["release_year"].astype(str).dropna().tolist()

    # Filter out empty strings and "nan" strings
    years = [year for year in years if year and year.lower() != "nan"]

    return years

