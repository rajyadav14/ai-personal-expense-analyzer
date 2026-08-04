from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.analyzer import (
    calculate_category_spending,
    calculate_monthly_spending,
    calculate_summary,
    detect_unusual_expenses,
    get_top_transactions,
)
from src.data_loader import load_expense_data
from src.recommendations import (
    build_text_report,
    generate_recommendations,
)


st.set_page_config(
    page_title="AI Expense Analyzer",
    page_icon="💰",
    layout="wide",
)


def format_currency(value: float) -> str:
    """
    Convert a numeric amount into Indian currency display format.
    """

    return f"₹{value:,.2f}"


def display_dashboard(
    dataframe: pd.DataFrame,
    monthly_budget: float,
) -> None:
    """
    Display the complete expense dashboard.
    """

    summary = calculate_summary(dataframe)

    category_spending = calculate_category_spending(dataframe)
    monthly_spending = calculate_monthly_spending(dataframe)
    unusual_expenses = detect_unusual_expenses(dataframe)
    top_transactions = get_top_transactions(dataframe)

    recommendations = generate_recommendations(
        dataframe=dataframe,
        monthly_budget=monthly_budget,
    )

    st.subheader("Expense overview")

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)

    metric_1.metric(
        label="Total spending",
        value=format_currency(summary["total_expense"]),
    )

    metric_2.metric(
        label="Average transaction",
        value=format_currency(summary["average_expense"]),
    )

    metric_3.metric(
        label="Transactions",
        value=summary["transaction_count"],
    )

    metric_4.metric(
        label="Top category",
        value=summary["highest_category"],
        delta=format_currency(
            summary["highest_category_amount"]
        ),
    )

    st.divider()

    chart_1, chart_2 = st.columns(2)

    with chart_1:
        st.subheader("Spending by category")

        category_chart = category_spending.set_index("category")[
            "amount"
        ]

        st.bar_chart(category_chart)

    with chart_2:
        st.subheader("Monthly spending")

        monthly_chart = monthly_spending.set_index("month")[
            "amount"
        ]

        st.line_chart(monthly_chart)

    st.divider()

    table_1, table_2 = st.columns(2)

    with table_1:
        st.subheader("Category breakdown")

        category_table = category_spending.copy()

        category_table["amount"] = category_table["amount"].map(
            format_currency
        )

        category_table["percentage"] = (
            category_table["percentage"].astype(str) + "%"
        )

        st.dataframe(
            category_table,
            use_container_width=True,
            hide_index=True,
        )

    with table_2:
        st.subheader("Largest transactions")

        top_table = top_transactions.copy()

        top_table["date"] = top_table["date"].dt.strftime(
            "%Y-%m-%d"
        )

        top_table["amount"] = top_table["amount"].map(
            format_currency
        )

        st.dataframe(
            top_table,
            use_container_width=True,
            hide_index=True,
        )

    st.divider()

    st.subheader("Unusual expense detection")

    if unusual_expenses.empty:
        st.success(
            "No statistically unusual transactions were detected."
        )
    else:
        st.warning(
            f"{len(unusual_expenses)} unusual transaction(s) detected."
        )

        unusual_table = unusual_expenses[
            [
                "date",
                "description",
                "category",
                "amount",
                "reason",
            ]
        ].copy()

        unusual_table["date"] = unusual_table[
            "date"
        ].dt.strftime("%Y-%m-%d")

        unusual_table["amount"] = unusual_table[
            "amount"
        ].map(format_currency)

        st.dataframe(
            unusual_table,
            use_container_width=True,
            hide_index=True,
        )

    st.divider()

    st.subheader("AI-style recommendations")

    for recommendation in recommendations:
        st.write(f"✅ {recommendation}")

    report = build_text_report(
        dataframe=dataframe,
        recommendations=recommendations,
    )

    st.download_button(
        label="Download analysis report",
        data=report,
        file_name="expense_analysis_report.txt",
        mime="text/plain",
    )

    with st.expander("View cleaned expense data"):
        cleaned_data = dataframe.copy()

        cleaned_data["date"] = cleaned_data[
            "date"
        ].dt.strftime("%Y-%m-%d")

        st.dataframe(
            cleaned_data,
            use_container_width=True,
            hide_index=True,
        )


def main() -> None:
    """
    Run the Streamlit application.
    """

    st.title("💰 AI-Powered Personal Expense Analyzer")

    st.write(
        "Upload your expense CSV to understand spending patterns, "
        "detect unusual transactions and receive practical recommendations."
    )

    st.info(
        "Your file is processed during the active session. "
        "This learning application does not intentionally save it."
    )

    with st.sidebar:
        st.header("Configuration")

        monthly_budget = st.number_input(
            label="Monthly spending budget",
            min_value=1000.0,
            value=100000.0,
            step=1000.0,
        )

        st.markdown(
            """
            Required CSV columns:

            - `date`
            - `description`
            - `category`
            - `amount`
            - `payment_method`
            """
        )

    uploaded_file = st.file_uploader(
        label="Upload expense CSV",
        type=["csv"],
    )

    use_sample_data = st.checkbox(
        "Use included sample data",
        value=uploaded_file is None,
    )

    if uploaded_file is not None:
        data_source = uploaded_file
    elif use_sample_data:
        data_source = Path("data/sample_expenses.csv")
    else:
        st.warning(
            "Upload a CSV file or select the sample-data option."
        )
        return

    try:
        expense_data = load_expense_data(data_source)
    except ValueError as error:
        st.error(str(error))
        return

    display_dashboard(
        dataframe=expense_data,
        monthly_budget=monthly_budget,
    )


if __name__ == "__main__":
    main()