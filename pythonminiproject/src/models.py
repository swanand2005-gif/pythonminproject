from dataclasses import dataclass, asdict
from typing import Optional

VALID_STATUSES = {"Available", "Issued", "Under Repair", "Retired"}


@dataclass
class Asset:
    asset_id: str
    name: str
    category: str
    purchase_date: str
    condition: str
    status: str = "Available"

    def __str__(self) -> str:
        return (
            f"[{self.asset_id}] {self.name} ({self.category}) | "
            f"Purchased: {self.purchase_date} | Condition: {self.condition} | Status: {self.status}"
        )

    def __repr__(self) -> str:
        return (
            f"Asset(asset_id={self.asset_id!r}, name={self.name!r}, "
            f"category={self.category!r}, status={self.status!r})"
        )

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Asset":
        return cls(**data)


@dataclass
class Transaction:
    transaction_id: str
    asset_id: str
    borrower_name: str
    issue_date: str
    expected_return_date: str
    actual_return_date: Optional[str] = None

    def __str__(self) -> str:
        ret = f"Returned: {self.actual_return_date}" if self.actual_return_date else f"Expected Return: {self.expected_return_date}"
        return (
            f"Tx {self.transaction_id}: Asset {self.asset_id} -> "
            f"{self.borrower_name} (Issued: {self.issue_date}, {ret})"
        )

    def __repr__(self) -> str:
        return (
            f"Transaction(transaction_id={self.transaction_id!r}, asset_id={self.asset_id!r}, "
            f"borrower_name={self.borrower_name!r}, actual_return_date={self.actual_return_date!r})"
        )

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        return cls(**data)
   