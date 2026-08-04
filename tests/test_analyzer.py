import pandas as pd

from src.analyzer import (
    calculate_category_spending,
    calculate_summary,
    detect_unusual_expenses,
)


def create_test_dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-01-01",
                    "2026-01-02",
                    "2026-01-03",
                    "2026-01-04",
                ]
            ),
            "description": [
                "Rent",
                "Food",
                "Fuel",
                "Laptop",
            ],
            "category": [
                "Housing",
                "Food",
                "Transport",
                "Shopping",
            ],
            "amount": [
                20000,
                1000,
                1500,
                100000,
            ],
            "payment_method": [
                "Bank Transfer",
                "UPI",
                "UPI",
                "Credit Card",
            ],
            "month": [
                "2026-01",
                "2026-01",
                "2026-01",
                "2026-01",
            ],
        }
    )


def test_calculate_summary() -> None:
    dataframe = create_test_dataframe()

    result = calculate_summary(dataframe)

    assert result["total_expense"] == 122500
    assert result["transaction_count"] == 4
    assert result["largest_transaction_amount"] == 100000


def test_category_spending() -> None:
    dataframe = create_test_dataframe()

    result = calculate_category_spending(dataframe)

    assert len(result) == 4
    assert result.iloc[0]["category"] == "Shopping"


def test_detect_unusual_expenses_returns_dataframe() -> None:
    dataframe = create_test_dataframe()

    result = detect_unusual_expenses(
        dataframe,
        multiplier=1.0,
    )

    assert isinstance(result, pd.DataFrame)