import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.storage import JSONStorage, StorageError
from src.services import InventoryService, ValidationError


def handle_add_asset(service: InventoryService) -> None:
    asset_id = input("Asset ID (e.g., LAP-001): ")
    name = input("Asset Name: ")
    category = input("Category (Laptop/Projector/Router/Lab Kit): ")
    purchase_date = input("Purchase Date (YYYY-MM-DD): ")
    condition = input("Condition (Good/Fair/Needs Check): ")
    asset = service.create_asset(asset_id, name, category, purchase_date, condition)
    print(f"Created: {asset}")


def handle_list_assets(service: InventoryService) -> None:
    assets = service.list_assets()
    if not assets:
        print("No assets registered.")
        return
    for asset in assets:
        print(asset)


def handle_search_assets(service: InventoryService) -> None:
    query = input("Search by ID, name, category, or status: ")
    results = service.search_assets(query)
    if not results:
        print("No matching assets found.")
        return
    for asset in results:
        print(asset)


def handle_update_asset(service: InventoryService) -> None:
    asset_id = input("Asset ID to update: ")
    name = input("New Name (leave blank to skip): ")
    category = input("New Category (leave blank to skip): ")
    condition = input("New Condition (leave blank to skip): ")
    status = input("New Status [Available/Under Repair/Retired] (leave blank to skip): ")
    updated = service.update_asset(
        asset_id, name=name, category=category, condition=condition, status=status
    )
    print(f"Updated: {updated}")


def handle_delete_asset(service: InventoryService) -> None:
    asset_id = input("Asset ID to delete: ")
    service.delete_asset(asset_id)
    print(f"Asset '{asset_id.strip().upper()}' deleted.")


def handle_issue_asset(service: InventoryService) -> None:
    asset_id = input("Asset ID to issue: ")
    borrower = input("Borrower Name: ")
    issue_date = input("Issue Date (YYYY-MM-DD): ")
    expected_return = input("Expected Return Date (YYYY-MM-DD): ")
    tx = service.issue_asset(asset_id, borrower, issue_date, expected_return)
    print(f"Issued successfully -> {tx}")


def handle_return_asset(service: InventoryService) -> None:
    asset_id = input("Asset ID to return: ")
    return_date = input("Actual Return Date (YYYY-MM-DD): ")
    condition = input("Condition on return (leave blank if unchanged): ")
    tx = service.return_asset(asset_id, return_date, condition_on_return=condition)
    print(f"Returned successfully -> {tx}")


def handle_list_transactions(service: InventoryService) -> None:
    transactions = service.list_transactions()
    if not transactions:
        print("No transactions recorded.")
        return
    for tx in transactions:
        print(tx)


def main() -> None:
    storage_path = PROJECT_ROOT / "data" / "assets.json"
    storage = JSONStorage(str(storage_path))
    service = InventoryService(storage)

    actions = {
        "1": ("Add Asset (Create)", handle_add_asset),
        "2": ("List All Assets (Read)", handle_list_assets),
        "3": ("Search Assets (Read)", handle_search_assets),
        "4": ("Update Asset (Update)", handle_update_asset),
        "5": ("Delete Asset (Delete)", handle_delete_asset),
        "6": ("Issue Asset", handle_issue_asset),
        "7": ("Return Asset", handle_return_asset),
        "8": ("View Issue/Return History", handle_list_transactions),
    }

    while True:
        print("\n=== Campus Asset & Lab Inventory ===")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("0. Exit")

        choice = input("Select an option: ").strip()
        if choice == "0":
            print("Exiting inventory system.")
            break
        if choice not in actions:
            print("Invalid menu option.")
            continue

        try:
            actions[choice][1](service)
        except (ValidationError, StorageError) as e:
            print(f"[Error] {e}")


if __name__ == "__main__":
    main()