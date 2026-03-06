import pandas as pd
from datetime import datetime
from schemas import Transaction, MonthlySummary, DashboardData

# ── Keyword-based auto-categorisation ──────────────────────────────────────
CATEGORIES = {
    "Food & Groceries": [
        "tesco", "lidl", "aldi", "sainsbury", "waitrose", "asda", "morrisons",
        "supermarket", "restaurant", "cafe", "coffee", "mcdonald", "kfc",
        "burger", "pizza", "sushi", "bakery", "deli"
    ],
    "Transport": [
        "uber", "bolt", "taxi", "fuel", "petrol", "parking", "bus", "train",
        "metro", "subway", "rail", "flight", "ryanair", "easyjet", "ferry"
    ],
    "Entertainment": [
        "netflix", "spotify", "disney", "hbo", "cinema", "steam", "playstation",
        "xbox", "youtube", "twitch", "prime video", "apple tv", "ticket"
    ],
    "Bills & Utilities": [
        "electricity", "water", "gas", "internet", "phone", "mobile", "rent",
        "insurance", "mortgage", "broadband", "council tax", "subscription"
    ],
    "Shopping": [
        "amazon", "zara", "h&m", "ebay", "asos", "nike", "adidas", "ikea",
        "primark", "next", "boots", "pharmacy", "argos", "currys"
    ],
    "Health & Fitness": [
        "gym", "fitness", "sport", "doctor", "dentist", "pharmacy",
        "hospital", "clinic", "health", "medical"
    ],
    "Income": [
        "salary", "wage", "payroll", "payment received", "transfer in",
        "refund", "cashback", "dividend", "interest"
    ],
}

def categorise(description: str) -> str:
    """Match a transaction description to a category."""
    desc = description.lower()
    for category, keywords in CATEGORIES.items():
        if any(kw in desc for kw in keywords):
            return category
    return "Other"


# ── CSV Parsing ─────────────────────────────────────────────────────────────
COLUMN_ALIASES = {
    "date":        ["date", "transaction date", "value date", "trans date"],
    "description": ["description", "details", "narrative", "merchant", "name", "memo"],
    "amount":      ["amount", "value", "debit/credit", "transaction amount"],
    "balance":     ["balance", "running balance", "account balance"],
}

def normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename whatever columns the CSV uses to our standard names."""
    rename_map = {}
    lower_cols = {c.lower().strip(): c for c in df.columns}
    for standard, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lower_cols:
                rename_map[lower_cols[alias]] = standard
                break
    df = df.rename(columns=rename_map)
    required = {"date", "description", "amount"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(
            f"Could not find columns: {missing}. "
            f"Your CSV has: {list(df.columns)}"
        )
    return df


def parse_csv(filepath: str) -> DashboardData:
    """
    Read a bank-export CSV and return a fully populated DashboardData object.
    Handles common formatting quirks (currency symbols, parentheses for negatives).
    """
    df = pd.read_csv(filepath, thousands=",", skipinitialspace=True)
    df = normalise_columns(df)

    # ── Clean amount column ────────────────────────────────────────────────
    df["amount"] = (
        df["amount"]
        .astype(str)
        .str.replace(r"[£€$,]", "", regex=True)   # strip currency symbols
        .str.replace(r"\((.+)\)", r"-\1", regex=True)  # (45.00) → -45.00
        .str.strip()
    )
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)

    # ── Clean date column ──────────────────────────────────────────────────
    df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date")

    # ── Balance column (optional) ──────────────────────────────────────────
    if "balance" in df.columns:
        df["balance"] = (
            df["balance"]
            .astype(str)
            .str.replace(r"[£€$,]", "", regex=True)
            .str.strip()
        )
        df["balance"] = pd.to_numeric(df["balance"], errors="coerce")
    else:
        df["balance"] = None

    # ── Categorise ─────────────────────────────────────────────────────────
    df["category"] = df["description"].astype(str).apply(categorise)

    # ── Build Transaction list ─────────────────────────────────────────────
    transactions = [
        Transaction(
            date=row["date"].strftime("%Y-%m-%d"),
            description=str(row["description"]),
            amount=round(float(row["amount"]), 2),
            category=row["category"],
            balance=round(float(row["balance"]), 2) if pd.notna(row.get("balance")) else None,
        )
        for _, row in df.iterrows()
    ]

    # ── Summary stats ──────────────────────────────────────────────────────
    income     = df[df["amount"] > 0]["amount"].sum()
    expenses   = df[df["amount"] < 0]["amount"].sum()
    net        = income + expenses

    # Spending by category (expenses only, positive values for display)
    expense_df = df[df["amount"] < 0].copy()
    category_totals = (
        expense_df.groupby("category")["amount"]
        .sum()
        .abs()
        .sort_values(ascending=False)
        .to_dict()
    )

    # Monthly spending breakdown
    df["month"] = df["date"].dt.to_period("M")
    monthly_raw = (
        df[df["amount"] < 0]
        .groupby("month")["amount"]
        .sum()
        .abs()
        .sort_index()
    )
    monthly_summaries = [
        MonthlySummary(month=str(period), total_spent=round(float(val), 2))
        for period, val in monthly_raw.items()
    ]

    # Balance over time (for line chart)
    balance_over_time = []
    if "balance" in df.columns and df["balance"].notna().any():
        bal_df = df[df["balance"].notna()][["date", "balance"]]
        balance_over_time = [
            {"date": row["date"].strftime("%Y-%m-%d"), "balance": round(float(row["balance"]), 2)}
            for _, row in bal_df.iterrows()
        ]

    return DashboardData(
        transactions=transactions,
        total_income=round(float(income), 2),
        total_expenses=round(float(abs(expenses)), 2),
        net_savings=round(float(net), 2),
        category_totals={k: round(v, 2) for k, v in category_totals.items()},
        monthly_summaries=monthly_summaries,
        balance_over_time=balance_over_time,
        date_range={
            "from": df["date"].min().strftime("%d %b %Y"),
            "to":   df["date"].max().strftime("%d %b %Y"),
        }
    )