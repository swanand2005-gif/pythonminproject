import unittest
import tempfile
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.storage import JSONStorage, StorageError
from src.services import InventoryService, ValidationError


class TestCampusInventory(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_assets.json"
        self.storage = JSONStorage(str(self.db_path))
        self.service = InventoryService(self.storage)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_search_update_and_duplicate_id_rejected(self):
        asset = self.service.create_asset("LAP-01", "Dell Latitude", "Laptop", "2026-01-15", "Good")
        self.assertEqual(asset.asset_id, "LAP-01")

        # Duplicate ID rejected
        with self.assertRaises(ValidationError):
            self.service.create_asset("LAP-01", "Another Laptop", "Laptop", "2026-01-16", "Good")

        # Search
        matches = self.service.search_assets("latitude")
        self.assertEqual(len(matches), 1)

        # Update
        updated = self.service.update_asset("LAP-01", condition="Fair", status="Under Repair")
        self.assertEqual(updated.condition, "Fair")
        self.assertEqual(updated.status, "Under Repair")

    def test_invalid_date_and_empty_fields(self):
        with self.assertRaises(ValidationError):
            self.service.create_asset("", "Projector", "Projector", "2026-01-15", "Good")
        with self.assertRaises(ValidationError):
            self.service.create_asset("PRJ-01", "Epson", "Projector", "15-01-2026", "Good")

    def test_issue_block_delete_and_return_workflow(self):
        self.service.create_asset("RTR-01", "Cisco Router", "Router", "2025-11-10", "Good")
        self.service.issue_asset("RTR-01", "Prof. Sharma", "2026-02-01", "2026-02-10")

        # Deleting an issued asset must be blocked
        with self.assertRaises(ValidationError):
            self.service.delete_asset("RTR-01")

        # Returning makes it available and deletable
        self.service.return_asset("RTR-01", "2026-02-09", condition_on_return="Good")
        self.service.delete_asset("RTR-01")
        self.assertEqual(len(self.service.list_assets()), 0)

    def test_missing_and_empty_json_initialization(self):
        self.assertFalse(self.db_path.exists())
        self.assertEqual(self.service.list_assets(), [])
        self.assertTrue(self.db_path.exists())

        self.db_path.write_text("", encoding="utf-8")
        self.assertEqual(self.service.list_assets(), [])

    def test_malformed_json_raises_storage_error(self):
        self.db_path.write_text("{broken_json:", encoding="utf-8")
        with self.assertRaises(StorageError):
            self.service.list_assets()


if __name__ == "__main__":
    unittest.main()