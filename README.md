# BloodBridge-DZ 🩸🏥

A modular hospital blood inventory manager and emergency donor-dispatch engine built to eliminate blood shortages and expiration waste across Algerian medical centers.

## Real-World Problem
During surgical emergencies, families often lose critical time searching manually for compatible donors—especially for rare Rh-negative blood types—while existing hospital units risk expiring if inter-hospital stock visibility is fragmented.

## Architecture & Key Features
- **Clinical ABO/Rh Compatibility Engine (`compatibility.py`):** Enforces medically accurate red blood cell compatibility rules across all 8 blood groups.
- **FIFO Inventory & Expiry Prevention (`engine.py`):** Prioritizes local stock and earliest-expiring units first, flagging units within 5 days of expiration for immediate redistribution.
- **Smart Donor Ranking Algorithm (`engine.py`):** Filters out donors within the mandatory 90-day post-donation recovery window and scores eligible donors by district proximity, exact blood-type match (to conserve universal O- reserves), verification status, and donation history.
- **JSON Audit Trail (`storage.py`):** Logs every emergency allocation and donor dispatch for hospital traceability.

## Project Structure
```text
BloodBridge-DZ/
├── blood_bridge/
│   ├── __init__.py
│   ├── models.py
│   ├── compatibility.py
│   ├── engine.py
│   └── storage.py
├── main.py
└── README.md
