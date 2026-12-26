"""Generate a realistic synthetic e-commerce sales dataset.

This script creates reproducible transaction data for educational/demo use.
It intentionally includes a small amount of messy data (missing values,
duplicate rows, inconsistent category casing) so the cleaning pipeline can
demonstrate its work. All data is synthetic — not real business data.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import (
    CATEGORIES,
    CATEGORY_PRICE_RANGES,
    CATEGORY_PRODUCTS,
    DATASET_ROWS,
    END_DATE,
    PAYMENT_METHODS,
    RANDOM_SEED,
    RAW_DATA_PATH,
    REGIONS,
    START_DATE,
    SYNTHETIC_DATA_NOTE,
)

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Krishna",
    "Ishaan", "Shaurya", "Ananya", "Diya", "Aadhya", "Isha", "Myra", "Sara",
    "Priya", "Kavya", "Riya", "Meera", "Rahul", "Amit", "Neha", "Pooja",
    "Vikram", "Suresh", "Anita", "Sunita", "Kiran", "Deepak", "Nisha", "Rohan",
    "Sneha", "Manish", "Karthik", "Divya", "Sanjay", "Lakshmi", "Arun", "Pallavi",
]
LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Gupta", "Singh", "Kumar", "Reddy", "Nair",
    "Iyer", "Das", "Joshi", "Mehta", "Shah", "Rao", "Kapoor", "Bose",
    "Mishra", "Chopra", "Malhotra", "Agarwal",
]


def _random_date(start: datetime, end: datetime, rng: random.Random) -> datetime:
    delta = end - start
    # Slight seasonality: boost Nov/Dec and summer months by re-sampling
    for _ in range(5):
        day_offset = rng.randint(0, delta.days)
        dt = start + timedelta(days=day_offset)
        # acceptance weights by month (higher = more sales)
        month_weight = {
            1: 0.8, 2: 0.7, 3: 0.9, 4: 0.9, 5: 1.0, 6: 1.1,
            7: 1.0, 8: 0.95, 9: 0.9, 10: 1.1, 11: 1.3, 12: 1.4,
        }[dt.month]
        if rng.random() < month_weight / 1.4:
            # add intraday randomness
            dt = dt.replace(hour=rng.randint(8, 22), minute=rng.randint(0, 59))
            return dt
    dt = start + timedelta(days=rng.randint(0, delta.days))
    return dt.replace(hour=rng.randint(8, 22), minute=rng.randint(0, 59))


def generate_dataset(n_rows: int = DATASET_ROWS, seed: int = RANDOM_SEED) -> pd.DataFrame:
    rng = random.Random(seed)
    np.random.seed(seed)

    start = datetime.strptime(START_DATE, "%Y-%m-%d")
    end = datetime.strptime(END_DATE, "%Y-%m-%d")

    # Create a customer pool with different buying behaviors
    n_customers = max(350, n_rows // 12)
    customers = []
    for i in range(1, n_customers + 1):
        name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        # behavior: 'vip' (frequent/high spend), 'regular', 'occasional'
        roll = rng.random()
        if roll < 0.10:
            segment = "vip"
        elif roll < 0.55:
            segment = "regular"
        else:
            segment = "occasional"
        customers.append({"customer_id": f"CUST-{i:04d}", "customer_name": name, "segment": segment})

    # weights for sampling customers by segment (creates Pareto-like distribution)
    weights = []
    for c in customers:
        if c["segment"] == "vip":
            weights.append(6.0)
        elif c["segment"] == "regular":
            weights.append(2.0)
        else:
            weights.append(0.7)
    weight_sum = sum(weights)
    probs = [w / weight_sum for w in weights]

    rows = []
    for i in range(1, n_rows + 1):
        cust = rng.choices(customers, weights=probs, k=1)[0]
        category = rng.choice(CATEGORIES)
        product = rng.choice(CATEGORY_PRODUCTS[category])
        low, high = CATEGORY_PRICE_RANGES[category]

        # VIPs tend to buy pricier items / higher quantities
        if cust["segment"] == "vip":
            unit_price = round(rng.uniform(low + (high - low) * 0.3, high), 2)
            quantity = rng.choices([1, 2, 3, 4, 5], weights=[20, 30, 25, 15, 10])[0]
        elif cust["segment"] == "regular":
            unit_price = round(rng.uniform(low, high * 0.75), 2)
            quantity = rng.choices([1, 2, 3, 4], weights=[40, 35, 20, 5])[0]
        else:
            unit_price = round(rng.uniform(low, high * 0.5), 2)
            quantity = rng.choices([1, 2, 3], weights=[65, 25, 10])[0]

        amount = round(quantity * unit_price, 2)
        order_dt = _random_date(start, end, rng)

        rows.append(
            {
                "order_id": f"ORD-{i:06d}",
                "order_date": order_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "customer_id": cust["customer_id"],
                "customer_name": cust["customer_name"],
                "category": category,
                "product_name": product,
                "quantity": quantity,
                "unit_price": unit_price,
                "amount": amount,
                "payment_method": rng.choice(PAYMENT_METHODS),
                "region": rng.choice(REGIONS),
            }
        )

    df = pd.DataFrame(rows)

    # --- Inject small, realistic data quality issues for the cleaning demo ---
    messy = df.copy()

    # 1) A few missing values
    missing_idx = messy.sample(n=25, random_state=seed).index
    for j, idx in enumerate(missing_idx[:8]):
        messy.loc[idx, "region"] = np.nan
    for idx in missing_idx[8:15]:
        messy.loc[idx, "payment_method"] = np.nan
    for idx in missing_idx[15:20]:
        messy.loc[idx, "customer_name"] = np.nan
    for idx in missing_idx[20:23]:
        messy.loc[idx, "quantity"] = np.nan
    for idx in missing_idx[23:25]:
        messy.loc[idx, "unit_price"] = np.nan

    # 2) A few inconsistent category names
    cat_idx = messy.sample(n=30, random_state=seed + 1).index
    for k, idx in enumerate(cat_idx):
        original = messy.loc[idx, "category"]
        variants = {
            "Electronics": ["electronics", "ELECTRONICS", "Electonic"],
            "Fashion": ["fashion", "FASHION"],
            "Home": ["home", "HOME & LIVING", "Home "],
            "Books": ["books", "Book"],
            "Sports": ["sports", "SPORTS"],
            "Beauty": ["beauty", "BEAUTY", "Beauty "],
        }
        messy.loc[idx, "category"] = rng.choice(variants.get(original, [original]))

    # 3) A few duplicate rows (exact duplicates of existing rows)
    dup_rows = messy.sample(n=15, random_state=seed + 2)
    messy = pd.concat([messy, dup_rows], ignore_index=True)

    # 4) A few invalid dates
    bad_date_idx = messy.sample(n=5, random_state=seed + 3).index
    bad_dates = ["2024-13-40", "not_a_date", "31/02/2024", "2023-00-10", ""]
    for idx, val in zip(bad_date_idx, bad_dates):
        messy.loc[idx, "order_date"] = val

    # 5) A few invalid numeric values (negative quantity/price)
    bad_num_idx = messy.sample(n=6, random_state=seed + 4).index
    for j, idx in enumerate(bad_num_idx[:3]):
        messy.loc[idx, "quantity"] = -1
    for idx in bad_num_idx[3:]:
        messy.loc[idx, "unit_price"] = -50.0

    # Shuffle
    messy = messy.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    # Ensure amount column is consistent for clean rows; leave some as-is
    # (cleaning will recalculate anyway)
    return messy


def main() -> None:
    df = generate_dataset()
    out_path = ROOT / RAW_DATA_PATH
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"Generated synthetic dataset: {out_path}")
    print(f"Rows: {len(df)}  Columns: {len(df.columns)}")
    print(f"NOTE: {SYNTHETIC_DATA_NOTE}")


if __name__ == "__main__":
    main()
