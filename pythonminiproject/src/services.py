from datetime import datetime
from typing import List, Optional
from src.models import Asset, Transaction, VALID_STATUSES
from src.storage import JSONStorage


class ValidationError(Exception):
    """Raised when business rules or input validations fail."""


class InventoryService:
    def __init__(self, storage: JSONStorage):
        self.storage = storage

    @staticmethod
    def _validate_date(date_str: str, field_name: str) -> datetime:
        try:
            return datetime.strptime(date_str.strip(), "%Y-%m-%d")
        except ValueError:
            raise ValidationError(f"Invalid {field_name} '{date_str}'. Expected YYYY-MM-DD.")

    @staticmethod
    def _require_non_empty(value: str, field_name: str) -> str:
        if not value or not value.strip():
            raise ValidationError(f"{field_name} cannot be empty.")
        return value.strip()

    def create_asset(
        self, asset_id: str, name: str, category: str, purchase_date: str, condition: str
    ) -> Asset:
        asset_id = self._require_non_empty(asset_id, "Asset ID").upper()
        name = self._require_non_empty(name, "Asset Name")
        category = self._require_non_empty(category, "Category")
        condition = self._require_non_empty(condition, "Condition")
        self._validate_date(purchase_date, "Purchase Date")

        data = self.storage.load()
        if any(a["asset_id"] == asset_id for a in data["assets"]):
            raise ValidationError(f"Duplicate Asset ID '{asset_id}'. Asset IDs must be unique.")

        new_asset = Asset(
            asset_id=asset_id,
            name=name,
            category=category,
            purchase_date=purchase_date.strip(),
            condition=condition,
            status="Available",
        )
        data["assets"].append(new_asset.to_dict())
        self.storage.save(data)
        return new_asset

    def list_assets(self) -> List[Asset]:
        data = self.storage.load()
        return [Asset.from_dict(a) for a in data["assets"]]

    def search_assets(self, query: str) -> List[Asset]:
        q = self._require_non_empty(query, "Search Query").lower()
        return [
            a for a in self.list_assets()
            if q in a.asset_id.lower()
            or q in a.name.lower()
            or q in a.category.lower()
            or q in a.status.lower()
        ]

    def update_asset(
        self,
        asset_id: str,
        name: Optional[str] = None,
        category: Optional[str] = None,
        condition: Optional[str] = None,
        status: Optional[str] = None,
    ) -> Asset:
        asset_id = self._require_non_empty(asset_id, "Asset ID").upper()
        data = self.storage.load()

        for item in data["assets"]:
            if item["asset_id"] == asset_id:
                if name and name.strip():
                    item["name"] = name.strip()
                if category and category.strip():
                    item["category"] = category.strip()
                if condition and condition.strip():
                    item["condition"] = condition.strip()
                if status and status.strip():
                    clean_status = status.strip()
                    if clean_status not in VALID_STATUSES:
                        raise ValidationError(f"Invalid status '{clean_status}'. Choose from: {', '.join(sorted(VALID_STATUSES))}")
                    if item["status"] == "Issued" and clean_status == "Available":
                        raise ValidationError("Use the Return workflow to mark an issued asset as Available.")
                    if item["status"] != "Issued" and clean_status == "Issued":
                        raise ValidationError("Use the Issue workflow to issue an asset to a borrower.")
                    item["status"] = clean_status

                self.storage.save(data)
                return Asset.from_dict(item)

        raise ValidationError(f"Asset ID '{asset_id}' not found.")

    def delete_asset(self, asset_id: str) -> None:
        asset_id = self._require_non_empty(asset_id, "Asset ID").upper()
        data = self.storage.load()

        for idx, item in enumerate(data["assets"]):
            if item["asset_id"] == asset_id:
                if item["status"] == "Issued":
                    raise ValidationError(
                        f"Cannot delete asset '{asset_id}' because it is currently Issued. Return it first."
                    )
                data["assets"].pop(idx)
                self.storage.save(data)
                return

        raise ValidationError(f"Asset ID '{asset_id}' not found.")

    def issue_asset(
        self, asset_id: str, borrower_name: str, issue_date: str, expected_return_date: str
    ) -> Transaction:
        asset_id = self._require_non_empty(asset_id, "Asset ID").upper()
        borrower_name = self._require_non_empty(borrower_name, "Borrower Name")
        dt_issue = self._validate_date(issue_date, "Issue Date")
        dt_return = self._validate_date(expected_return_date, "Expected Return Date")

        if dt_return < dt_issue:
            raise ValidationError("Expected return date cannot be earlier than issue date.")

        data = self.storage.load()
        target_asset = next((a for a in data["assets"] if a["asset_id"] == asset_id), None)
        if not target_asset:
            raise ValidationError(f"Asset ID '{asset_id}' not found.")
        if target_asset["status"] != "Available":
            raise ValidationError(f"Asset '{asset_id}' is not available (current status: {target_asset['status']}).")

        tx_id = f"TX-{len(data['transactions']) + 1:04d}"
        tx = Transaction(
            transaction_id=tx_id,
            asset_id=asset_id,
            borrower_name=borrower_name,
            issue_date=issue_date.strip(),
            expected_return_date=expected_return_date.strip(),
        )
        target_asset["status"] = "Issued"
        data["transactions"].append(tx.to_dict())
        self.storage.save(data)
        return tx

    def return_asset(
        self, asset_id: str, return_date: str, condition_on_return: Optional[str] = None
    ) -> Transaction:
        asset_id = self._require_non_empty(asset_id, "Asset ID").upper()
        dt_return = self._validate_date(return_date, "Return Date")

        data = self.storage.load()
        target_asset = next((a for a in data["assets"] if a["asset_id"] == asset_id), None)
        if not target_asset:
            raise ValidationError(f"Asset ID '{asset_id}' not found.")
        if target_asset["status"] != "Issued":
            raise ValidationError(f"Asset '{asset_id}' is not currently issued.")

        open_tx = next(
            (t for t in reversed(data["transactions"]) if t["asset_id"] == asset_id and t["actual_return_date"] is None),
            None,
        )
        if not open_tx:
            raise ValidationError(f"No active issue transaction found for '{asset_id}'.")

        dt_issue = self._validate_date(open_tx["issue_date"], "Issue Date")
        if dt_return < dt_issue:
            raise ValidationError("Actual return date cannot be earlier than issue date.")

        open_tx["actual_return_date"] = return_date.strip()
        target_asset["status"] = "Available"
        if condition_on_return and condition_on_return.strip():
            target_asset["condition"] = condition_on_return.strip()

        self.storage.save(data)
        return Transaction.from_dict(open_tx)

    def list_transactions(self) -> List[Transaction]:
        data = self.storage.load()
        return [Transaction.from_dict(t) for t in data["transactions"]]
