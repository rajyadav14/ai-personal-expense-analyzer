from __future__ import annotations

import pandas as pd


ESSENTIAL_CATEGORIES = {
    "Housing",
    "Utilities",
    "Healthcare",
    "Education",
    "Groceries",
}


DISCRETIONARY_CATEGORIES = {
    "Entertainment",
    "Shopping",
    "Food",
    "Travel",
}


def generate_recommendations(
    dataframe: pd.DataFrame,
    monthly_budget: float,
) -> list[str]:
    """
    Generate rule-based expense recommendations.
    """

    recommendations: list[str] = []

    total_expense = float(dataframe["amount"].sum())

    monthly_spending = (
        dataframe.groupby("month")["amount"]
        .sum()
        .sort_index()
    )

    average_monthly_spending = float(monthly_spending.mean())

    category_spending = (
        dataframe.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    total_category_spending = float(category_spending.sum())

    if average_monthly_spending > monthly_budget:
        over_budget = average_monthly_spending - monthly_budget

        recommendations.append(
            f"Your average monthly spending is ₹{over_budget:,.0f} "
            "above your selected monthly budget."
        )
    else:
        remaining = monthly_budget - average_monthly_spending

        recommendations.append(
            f"You are spending approximately ₹{remaining:,.0f} "
            "below your selected monthly budget."
        )

    discretionary_total = float(
        dataframe[
            dataframe["category"].isin(DISCRETIONARY_CATEGORIES)
        ]["amount"].sum()
    )

    discretionary_percentage = (
        discretionary_total / total_expense * 100
    )

    if discretionary_percentage > 25:
        recommendations.append(
            f"Discretionary categories represent "
            f"{discretionary_percentage:.1f}% of spending. "
            "Consider setting weekly limits for dining, shopping, "
            "travel and entertainment."
        )

    for category, amount in category_spending.items():
        percentage = amount / total_category_spending * 100

        if category == "Food" and percentage > 10:
            recommendations.append(
                "Food spending is relatively high. Try planning meals "
                "and limiting restaurant spending."
            )

        if category == "Shopping" and percentage > 10:
            recommendations.append(
                "Shopping is a significant expense. Consider using a "
                "24-hour waiting rule before non-essential purchases."
            )

        if category == "Entertainment" and percentage > 8:
            recommendations.append(
                "Review entertainment subscriptions and remove services "
                "that are rarely used."
            )

    if len(monthly_spending) >= 2:
        latest_month = float(monthly_spending.iloc[-1])
        previous_month = float(monthly_spending.iloc[-2])

        if previous_month > 0:
            change = (
                (latest_month - previous_month)
                / previous_month
                * 100
            )

            if change > 15:
                recommendations.append(
                    f"Spending increased by {change:.1f}% in the latest "
                    "month. Review the largest recent transactions."
                )
            elif change < -10:
                recommendations.append(
                    f"Good progress: spending decreased by "
                    f"{abs(change):.1f}% in the latest month."
                )

    savings_target = average_monthly_spending * 0.10

    recommendations.append(
        f"A practical starting target is to save at least "
        f"₹{savings_target:,.0f} per month, equal to 10% of your "
        "current average monthly spending."
    )

    return recommendations


def build_text_report(
    dataframe: pd.DataFrame,
    recommendations: list[str],
) -> str:
    """
    Create a text report that can be downloaded.
    """

    total_expense = dataframe["amount"].sum()
    transaction_count = len(dataframe)
    average_expense = dataframe["amount"].mean()

    category_spending = (
        dataframe.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    report_lines = [
        "AI PERSONAL EXPENSE ANALYSIS REPORT",
        "=" * 40,
        "",
        f"Total spending: ₹{total_expense:,.2f}",
        f"Number of transactions: {transaction_count}",
        f"Average transaction: ₹{average_expense:,.2f}",
        "",
        "CATEGORY SUMMARY",
        "-" * 40,
    ]

    for category, amount in category_spending.items():
        report_lines.append(
            f"{category}: ₹{amount:,.2f}"
        )

    report_lines.extend(
        [
            "",
            "RECOMMENDATIONS",
            "-" * 40,
        ]
    )

    for index, recommendation in enumerate(
        recommendations,
        start=1,
    ):
        report_lines.append(
            f"{index}. {recommendation}"
        )

    report_lines.extend(
        [
            "",
            "Important:",
            "These recommendations are educational and should not "
            "be treated as professional financial advice.",
        ]
    )

    return "\n".join(report_lines)