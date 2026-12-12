"""Reusable cleaning pipeline for Duka sales data."""

from typing import Tuple, List, Dict, Any
import pandas as pd


def audit_six_dimensions(df: pd.DataFrame) -> Dict[str, Any]:
    """Audit a DataFrame across six data-quality dimensions:
    Completeness, Uniqueness, Validity, Accuracy, Consistency, and Timeliness.
    """
    valid_branches = {"Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"}
    valid_products = {"Phone", "Laptop", "Headphones", "Tablet", "Charger"}
    valid_channels = {"In-store", "Online", "Phone order"}
    expected_prices = {
        "Phone": 15000,
        "Laptop": 65000,
        "Headphones": 2500,
        "Tablet": 28000,
        "Charger": 1200,
    }

    missing_by_col = df.isna().sum().to_dict()
    duplicate_order_ids = int(df["order_id"].duplicated().sum()) if "order_id" in df.columns else 0
    duplicate_full_rows = int(df.duplicated().sum())

    invalid_branch = int((~df["branch"].isin(valid_branches)).sum()) if "branch" in df.columns else 0
    invalid_product = int((~df["product"].isin(valid_products)).sum()) if "product" in df.columns else 0
    invalid_channel = int((~df["channel"].isin(valid_channels)).sum()) if "channel" in df.columns else 0
    invalid_qty = int((df["quantity"] <= 0).sum()) if "quantity" in df.columns else 0

    price_mismatch = 0
    if {"product", "unit_price"}.issubset(df.columns):
        mapped_price = df["product"].map(expected_prices)
        price_mismatch = int((df["unit_price"] != mapped_price).fillna(True).sum())

    dates = pd.to_datetime(df["order_date"], errors="coerce")
    unparsed_dates = int(dates.isna().sum())
    min_date = dates.min()
    max_date = dates.max()

    return {
        "completeness": {"row_count": len(df), "missing_by_col": missing_by_col},
        "uniqueness": {
            "duplicate_order_ids": duplicate_order_ids,
            "duplicate_full_rows": duplicate_full_rows,
        },
        "validity": {
            "invalid_branch": invalid_branch,
            "invalid_product": invalid_product,
            "invalid_channel": invalid_channel,
            "invalid_quantity": invalid_qty,
        },
        "accuracy": {"unit_price_mismatches": price_mismatch},
        "consistency": {"unparsed_order_dates": unparsed_dates},
        "timeliness": {
            "min_order_date": str(min_date.date()) if pd.notna(min_date) else None,
            "max_order_date": str(max_date.date()) if pd.notna(max_date) else None,
        },
    }


def clean_sales_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """Clean Duka sales records and return (clean_df, cleaning_log)."""
    log: List[Dict[str, Any]] = []
    clean_df = df.copy()
    initial_rows = len(clean_df)

    # 1. Standardise text fields
    for col in ["branch", "product", "channel"]:
        if col in clean_df.columns:
            clean_df[col] = clean_df[col].astype(str).str.strip()
    log.append({"step": "trim_strings", "rows_affected": initial_rows, "details": "Stripped leading/trailing whitespace on categorical columns."})

    # 2. Parse order_date and drop rows with unparseable dates or missing critical fields
    clean_df["order_date"] = pd.to_datetime(clean_df["order_date"], errors="coerce")
    before_drop_na = len(clean_df)
    clean_df = clean_df.dropna(subset=["order_id", "order_date", "branch", "product", "quantity", "channel"])
    log.append({
        "step": "drop_missing_critical",
        "rows_affected": before_drop_na - len(clean_df),
        "details": "Removed rows missing critical identifiers, dates, categories, or quantities.",
    })

    # 3. Deduplicate exact rows and duplicate order_id values
    before_dedup = len(clean_df)
    clean_df = clean_df.drop_duplicates()
    if "order_id" in clean_df.columns:
        clean_df = clean_df.drop_duplicates(subset=["order_id"], keep="first")
    log.append({
        "step": "deduplicate_orders",
        "rows_affected": before_dedup - len(clean_df),
        "details": "Removed exact duplicate rows and duplicate order_id records.",
    })

    # 4. Enforce valid quantities and canonical unit prices
    expected_prices = {
        "Phone": 15000,
        "Laptop": 65000,
        "Headphones": 2500,
        "Tablet": 28000,
        "Charger": 1200,
    }
    clean_df["quantity"] = pd.to_numeric(clean_df["quantity"], errors="coerce")
    before_qty = len(clean_df)
    clean_df = clean_df[clean_df["quantity"] > 0].copy()
    clean_df["quantity"] = clean_df["quantity"].astype(int)
    log.append({
        "step": "filter_positive_quantity",
        "rows_affected": before_qty - len(clean_df),
        "details": "Kept only orders with quantity greater than 0.",
    })

    clean_df["unit_price"] = clean_df["product"].map(expected_prices)
    clean_df["order_revenue"] = clean_df["quantity"] * clean_df["unit_price"]
    clean_df["order_month"] = clean_df["order_date"].dt.to_period("M").astype(str)
    log.append({
        "step": "compute_canonical_pricing_and_revenue",
        "rows_affected": len(clean_df),
        "details": "Applied canonical unit_price by product, calculated order_revenue, and extracted order_month.",
    })

    return clean_df.reset_index(drop=True), log
