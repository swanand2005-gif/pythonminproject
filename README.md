
# Campus Asset & Laboratory Inventory System

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library%20Only-brightgreen)
![Tests](https://img.shields.io/badge/Tests-unittest%20Passing-success)

> **MCA Python Programming — Industry Case Study 01**  
> A dependable, searchable, menu-driven CLI inventory and asset-tracking register built with modular Object-Oriented Python and crash-safe JSON persistence.

---

## 📋 Table of Contents
- [Problem Statement](#-problem-statement)
- [Key Features](#-key-features)
- [Project Structure](#-project-structure)
- [Setup & Installation](#-setup--installation)
- [Usage & Run Commands](#-usage--run-commands)
- [Sample Terminal Output](#-sample-terminal-output)
- [Architecture & Security Notes](#-architecture--security-notes)
- [AI Verification Log](#-ai-verification-log)
- [Known Limitations](#-known-limitations)

---

## 🎯 Problem Statement
Academic departments manage laptops, projectors, routers, and lab kits across multiple laboratories using manual paper registers. This leads to duplicated asset IDs, missing equipment, and lack of visibility into whether an item is available, issued, under repair, or retired. This project replaces the paper register with a structured Python CLI application featuring unique ID validation, issue/return lifecycle tracking, and atomic JSON persistence.

---

## ✨ Key Features
- **Full Asset CRUD Operations**:
  - **Create**: Register equipment with a unique `asset_id`, `name`, `category` (`Laptop`, `Projector`, `Router`, `Lab Kit`), `purchase_date` (`YYYY-MM-DD`),
