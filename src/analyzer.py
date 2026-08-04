from __future__ import annotations

from typing import Any

import pandas as pd


def calculate_summary(dataframe: pd.DataFrame) -> dict[str, Any]:
    """
    Calculate the main expense statistics.
    """

    total_expense = float(dataframe["amount"].sum())
    average_expense = float(dataframe["amount"].mean())
    median_expense = float(dataframe["amount"].median())

    largest_transaction_row = dataframe.loc[
        dataframe["amount"].idxmax()
    ]

    category_totals = (
        dataframe.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    highest_category = str(category_totals.index[0])
    highest_category_amount = float(category_totals.iloc[0])

    transaction_count = int(len(dataframe))

    return {
        "total_expense": total_expense,
        "average_expense": average_expense,
        "median_expense": median_expense,
        "transaction_count": transaction_count,
        "highest_category": highest_category,
        "highest_category_amount": highest_category_amount,
        "largest_transaction_description": str(
            largest_transaction_row["description"]
        ),
        "largest_transaction_amount": float(
            largest_transaction_row["amount"]
        ),
    }


def calculate_category_spending(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Return category-wise expense totals and percentages.
    """

    category_summary = (
        dataframe.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )

    total = category_summary["amount"].sum()

    category_summary["percentage"] = (
        category_summary["amount"] / total * 100
    ).round(2)

    return category_summary


def calculate_monthly_spending(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Return monthly expense totals.
    """

    monthly_summary = (
        dataframe.groupby("month", as_index=False)["amount"]
        .sum()
        .sort_values("month")
    )

    monthly_summary["change_percentage"] = (
        monthly_summary["amount"]
        .pct_change()
        .mul(100)
        .round(2)
    )

    return monthly_summary


def detect_unusual_expenses(
    dataframe: pd.DataFrame,
    multiplier: float = 2.0,
) -> pd.DataFrame:
    """
    Identify transactions that are unusually large.

    A transaction is considered unusual when its amount is
    greater than the average expense plus a multiple of the
    standard deviation.
    """

    average = dataframe["amount"].mean()
    standard_deviation = dataframe["amount"].std()

    if pd.isna(standard_deviation):
        return dataframe.iloc[0:0].copy()

    threshold = average + multiplier * standard_deviation

    unusual_expenses = dataframe[
        dataframe["amount"] > threshold
    ].copy()

    unusual_expenses["reason"] = (
        "Transaction is significantly higher than normal spending"
    )

    return unusual_expenses.sort_values(
        "amount",
        ascending=False,
    )


def get_top_transactions(
    dataframe: pd.DataFrame,
    limit: int = 5,
) -> pd.DataFrame:
    """
    Return the largest transactions.
    """

    columns = [
        "date",
        "description",
        "category",
        "amount",
        "payment_method",
    ]

    return (
        dataframe.nlargest(limit, "amount")[columns]
        .reset_index(drop=True)
    )