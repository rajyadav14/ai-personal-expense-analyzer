from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import BinaryIO

import pandas as pd


REQUIRED_COLUMNS = {
    "date",
    "description",
    "category",
    "amount",
    "payment_method",
}


def load_expense_data(
    file_source: str | Path | BinaryIO | BytesIO,
) -> pd.DataFrame:
    """
    Load expense data from a CSV file.

    Parameters
    ----------
    file_source:
        File path or uploaded file object.

    Returns
    -------
    pd.DataFrame
        Cleaned expense data.

    Raises
    ------
    ValueError
        If required columns are missing or the data is invalid.
    """

    try:
        dataframe = pd.read_csv(file_source)
    except Exception as exc:
        raise ValueError(
            "The file could not be read. Please upload a valid CSV file."
        ) from exc

    dataframe.columns = [
        column.strip().lower() for column in dataframe.columns
    ]

    missing_columns = REQUIRED_COLUMNS - set(dataframe.columns)

    if missing_columns:
        missing_list = ", ".join(sorted(missing_columns))
        raise ValueError(
            f"The CSV file is missing these columns: {missing_list}"
        )

    dataframe = dataframe.copy()

    dataframe["date"] = pd.to_datetime(
        dataframe["date"],
        errors="coerce",
    )

    dataframe["amount"] = pd.to_numeric(
        dataframe["amount"],
        errors="coerce",
    )

    dataframe["description"] = (
        dataframe["description"]
        .astype(str)
        .str.strip()
    )

    dataframe["category"] = (
        dataframe["category"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    dataframe["payment_method"] = (
        dataframe["payment_method"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    dataframe = dataframe.dropna(
        subset=["date", "amount", "category"]
    )

    dataframe = dataframe[dataframe["amount"] > 0]

    if dataframe.empty:
        raise ValueError(
            "No valid expense records were found after cleaning the file."
        )

    dataframe = dataframe.sort_values("date").reset_index(drop=True)

    dataframe["month"] = dataframe["date"].dt.to_period("M").astype(str)

    return dataframe