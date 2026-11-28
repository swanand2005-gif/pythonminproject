# Case Study 01: Campus Asset and Laboratory Inventory System

## Problem Statement
Academic departments manage laptops, projectors, routers, and lab kits across multiple laboratories using manual paper registers. This leads to duplicated asset IDs, missing equipment, and lack of visibility into whether an item is available, issued, under repair, or retired. This project provides a dependable, searchable, menu-driven Python CLI inventory system with JSON persistence and issue/return tracking.

## Features
- **Asset CRUD Operations**:
  - **Create**: Register assets with a unique ID, name, category (`Laptop`, `Projector`, `Router`, `Lab Kit`), purchase date (`YYYY-MM-DD`), condition, and status (`Available`, `Issued`, `Under Repair`, `Retired`).
  - **Read & Search**: View all registered assets or search case-insensitively by asset ID, name, category, or status.
  - **Update**: Modify asset metadata, condition, or status (enforcing workflow rules for issued items).
  - **Delete**: Remove retired or unneeded assets while blocking deletion of any currently `Issued` asset until returned.
- **Issue & Return Workflows**: Records borrower name, issue date, expected return date, and actual return date, updating asset availability and condition automatically.
- **Input Validation & Error Handling**: Rejects empty fields, duplicate IDs, malformed dates, and unknown IDs with clear error messages without crashing.
- **Resilient JSON Persistence**: Automatically creates `data/assets.json` if missing or empty, detects malformed or unwritable files gracefully, and uses atomic file replacement (`os.replace()`).
- **Modular OOP Architecture**: Separates data models (`models.py`), persistence (`storage.py`), business rules (`services.py`), and CLI presentation (`application.py`).

## Project Structure
```text
case-study-01/
├── README.md
├── AI_VERIFICATION_LOG.md
├── data/
│   └── assets.json
├── src/
│   ├── __init__.py
│   ├── models.py        # Asset and Transaction OOP classes
│   ├── storage.py       # Atomic JSON persistence and error handling
│   ├── services.py      # Business logic, validation, issue/return workflows
│   └── application.py   # Command-line menu interface
└── tests/
    └── test_inventory.py# pythonminproject
