"""Download a fixed snapshot and separate orders from two appended tables."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "superstore.csv"
URL = ("https://raw.githubusercontent.com/leonism/sample-superstore/"
       "1daa6302c8ec9c9f1ef4f4bf7eeb251e53aa3eff/data/superstore.csv")
DIGEST = "af443ca30d732c886f7a1d603f9492f98e9a88c268d47cbc146fe758b1f5d65d"


def load():
    """Use the cache only when its bytes match the reviewed source."""
    if DATA.exists():
        contents = DATA.read_bytes()
    else:
        with urlopen(URL, timeout=45) as response:
            contents = response.read()
    if sha256(contents).hexdigest() != DIGEST:
        raise ValueError("Unexpected CSV. Check data/README.md before replacing the cache.")
    if not DATA.exists():
        DATA.write_bytes(contents)
    return pd.read_csv(DATA, dtype="string")


def clean(raw):
    # This export stacks Orders, People and Returns under one header.
    people = raw.index[raw["Row ID"].eq("Person")].item()
    returns = raw.index[raw["Row ID"].eq("Returned")].item()
    orders = raw.iloc[:people].copy()
    flags = raw.iloc[returns + 1:]
    if not flags["Row ID"].eq("Yes").all() or not flags["Order ID"].isin(orders["Order ID"]).all():
        raise ValueError("Unexpected return records")
    for key in orders:
        orders[key] = orders[key].str.strip().replace("", pd.NA)
    audit = {"raw rows": len(raw), "sales rows": len(orders),
             "staff rows": returns - people - 1, "return flags": len(flags),
             "unique flagged orders": flags["Order ID"].nunique(),
             "exact copies removed": int(orders.duplicated().sum()),
             "missing postal codes": int(orders["Postal Code"].isna().sum())}
    orders = orders.drop_duplicates().copy()
    if orders["Row ID"].duplicated().any():
        raise ValueError("Conflicting line identifiers")
    audit["repeats ignoring row ID"] = int(orders.drop(columns="Row ID").duplicated().sum())
    if orders.drop(columns="Postal Code").isna().any().any():
        raise ValueError("Review incomplete orders before aggregation")
    orders["Postal Code"] = orders["Postal Code"].str.zfill(5).fillna("Unknown")
    for col in ["Order Date", "Ship Date"]:
        orders[col] = pd.to_datetime(orders[col], format="%m/%d/%Y")
    for col in ["Sales", "Profit", "Discount", "Quantity", "Row ID"]:
        orders[col] = pd.to_numeric(orders[col]).astype(float)
        if not np.isfinite(orders[col]).all():
            raise ValueError(col)
    for col in ["Quantity", "Row ID"]:
        if not (orders[col].gt(0) & orders[col].mod(1).eq(0)).all():
            raise ValueError(col)
        orders[col] = orders[col].astype(int)
    if (orders["Ship Date"] < orders["Order Date"]).any() or orders.Sales.lt(0).any():
        raise ValueError("Review dates or negative sales")
    if not orders.Discount.between(0, 1).all():
        raise ValueError("Discount outside [0, 1]")
    orders["Month"] = orders["Order Date"].dt.to_period("M").dt.to_timestamp()
    orders["Unit revenue"] = orders.Sales / orders.Quantity
    # Membership prevents repeated flags from multiplying order lines.
    orders["Flagged"] = orders["Order ID"].isin(flags["Order ID"].unique())
    q1, q3 = orders.Sales.quantile([0.25, 0.75])
    fence = q3 + 1.5 * (q3 - q1)
    orders["Large"] = orders.Sales > fence
    audit["upper sales fence"] = round(fence, 2)
    audit["large lines retained"] = int(orders.Large.sum())
    return orders, pd.Series(audit, name="Audit")


def monthly(df):
    totals = df.groupby("Month").Sales.sum().sort_index()
    if not totals.index.equals(pd.date_range(totals.index.min(), totals.index.max(), freq="MS")):
        raise ValueError("Missing month. Check coverage before forecasting.")
    return totals

