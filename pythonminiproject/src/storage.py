import json
import os
import tempfile
from pathlib import Path
from typing import Dict, Any


class StorageError(Exception):
    """Raised when reading or writing the JSON database fails."""


DEFAULT_DATA = {"assets": [], "transactions": []}


class JSONStorage:
    def __init__(self, filepath: str = "data/assets.json"):
        self.filepath = Path(filepath)

    def load(self) -> Dict[str, Any]:
        if not self.filepath.exists():
            self.save({"assets": [], "transactions": []})
            return {"assets": [], "transactions": []}

        try:
            content = self.filepath.read_text(encoding="utf-8").strip()
            if not content:
                self.save({"assets": [], "transactions": []})
                return {"assets": [], "transactions": []}

            data = json.loads(content)
            if not isinstance(data, dict) or "assets" not in data or "transactions" not in data:
                raise StorageError("Malformed JSON structure: missing 'assets' or 'transactions' keys.")
            if not isinstance(data["assets"], list) or not isinstance(data["transactions"], list):
                raise StorageError("Malformed JSON structure: 'assets' and 'transactions' must be lists.")
            return data
        except json.JSONDecodeError as e:
            raise StorageError(f"Corrupted JSON file at {self.filepath}: {e}") from e
        except OSError as e:
            raise StorageError(f"Unable to read {self.filepath}: {e}") from e

    def save(self, data: Dict[str, Any]) -> None:
        try:
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            fd, temp_path = tempfile.mkstemp(dir=str(self.filepath.parent), suffix=".tmp")
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                    json.dump(data, tmp_file, indent=4)
                    tmp_file.flush()
                    os.fsync(tmp_file.fileno())
                os.replace(temp_path, self.filepath)
            except Exception:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                raise
        except OSError as e:
            raise StorageError(f"Unable to write to {self.filepath} (check file/folder permissions): {e}") from e