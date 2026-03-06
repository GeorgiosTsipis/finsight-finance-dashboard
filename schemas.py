from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Transaction:
    date: str
    description: str
    amount: float
    category: str
    balance: Optional[float] = None

    @property
    def is_expense(self) -> bool:
        return self.amount < 0

    @property
    def display_amount(self) -> str:
        """Return a formatted string like -£45.20 or +£1,800.00"""
        sign = "+" if self.amount >= 0 else "-"
        return f"{sign}€{abs(self.amount):,.2f}"

    @property
    def amount_class(self) -> str:
        """CSS class for colouring — used in the template."""
        return "expense" if self.is_expense else "income"


@dataclass
class MonthlySummary:
    month: str        # e.g. "2024-01"
    total_spent: float

    @property
    def display_month(self) -> str:
        """Convert '2024-01' → 'Jan 2024' for chart labels."""
        from datetime import datetime
        try:
            return datetime.strptime(self.month, "%Y-%m").strftime("%b %Y")
        except ValueError:
            return self.month


@dataclass
class DashboardData:
    transactions: list
    total_income: float
    total_expenses: float
    net_savings: float
    category_totals: dict
    monthly_summaries: list
    balance_over_time: list
    date_range: dict = field(default_factory=dict)

    @property
    def savings_rate(self) -> float:
        """What % of income was saved."""
        if self.total_income == 0:
            return 0.0
        return round((self.net_savings / self.total_income) * 100, 1)

    @property
    def top_category(self) -> str:
        if not self.category_totals:
            return "N/A"
        return max(self.category_totals, key=self.category_totals.get)

    @property
    def transaction_count(self) -> int:
        return len(self.transactions)