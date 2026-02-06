"""
orders.py

Reusable functions for loading, cleaning, and summarising order data.
Keep logic here (VS Code-friendly), and keep notebooks thin.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pandas as pd


@dataclass(frozen=True)
class OrdersSummary:
    """
    A tiny typed container for results we compute from the orders table.
    """
    total_orders: int
    total_paid_orders: int
    total_revenue: float
    avg_paid_amount: float


def load_orders(csv_path: str) -> pd.DataFrame:
    """
    Load orders from a CSV file.

    Args:
        csv_path: Path to the orders CSV (e.g., "data/orders.csv").

    Returns:
        A pandas DataFrame with parsed dates.
    """
    df = pd.read_csv(csv_path)

    # Parse created_at to datetime (errors='coerce' turns bad dates into NaT)
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

    return df


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the orders data:
      - Ensure amount is numeric
      - Drop rows where amount is missing
      - Normalise status to lowercase
      - Keep only known statuses (paid/refunded/cancelled) for this mock

    Args:
        df: Raw orders DataFrame.

    Returns:
        Cleaned orders DataFrame.
    """
    cleaned = df.copy()

    cleaned["status"] = cleaned["status"].astype(str).str.lower().str.strip()
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")

    # Drop missing amounts (our business rule for this mock)
    cleaned = cleaned.dropna(subset=["amount"])

    allowed = {"paid", "refunded", "cancelled"}
    cleaned = cleaned[cleaned["status"].isin(allowed)]

    return cleaned


def summarise_orders(df: pd.DataFrame) -> OrdersSummary:
    """
    Produce a small summary from the (cleaned) orders table.

    Business rules for this mock:
      - Revenue only counts 'paid' orders
      - refunded/cancelled do not count toward revenue

    Args:
        df: Cleaned orders DataFrame.

    Returns:
        OrdersSummary with totals.
    """
    total_orders = int(len(df))

    paid = df[df["status"] == "paid"]
    total_paid_orders = int(len(paid))

    total_revenue = float(paid["amount"].sum()) if total_paid_orders > 0 else 0.0
    avg_paid_amount = float(paid["amount"].mean()) if total_paid_orders > 0 else 0.0

    return OrdersSummary(
        total_orders=total_orders,
        total_paid_orders=total_paid_orders,
        total_revenue=round(total_revenue, 2),
        avg_paid_amount=round(avg_paid_amount, 2),
    )


def revenue_by_customer(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute revenue per customer from paid orders.

    Args:
        df: Cleaned orders DataFrame.

    Returns:
        DataFrame with columns: customer, revenue
    """
    paid = df[df["status"] == "paid"]

    out = (
        paid.groupby("customer", as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "revenue"})
        .sort_values("revenue", ascending=False)
    )

    out["revenue"] = out["revenue"].round(2)
    return out
