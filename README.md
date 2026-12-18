# Order-to-Cash Management System

🚀 Live Application: https://order-to-cash-management-system.streamlit.app/

A Python-first learning project built with Streamlit, SQLAlchemy, SQLite, Pandas, Plotly and scikit-learn.

## Features
- Customer and product master data
- Order creation and order status tracking
- Stock validation and inventory movements
- Invoice generation and payment recording
- Shipment tracking and returns
- KPI dashboard and CSV/PDF reports
- Low-stock checks and a demonstration delivery-delay model
- Optional FastAPI endpoints

## Setup (Windows PowerShell)
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

If PowerShell blocks activation:
```powershell
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe -m streamlit run app.py
```

## Seed data
The app initializes tables and inserts sample data automatically on first run. To reseed after deleting the database:
```powershell
python -m database.seed_data
```

## Optional API
```powershell
uvicorn api:app --reload
```
Open http://127.0.0.1:8000/docs.

## Tests
```powershell
python -m pytest
```

## Important learning-project limitations
This is a local educational MVP, not production accounting or ERP software. It does not integrate a payment gateway, carrier, tax authority, or live AI provider. Tax rates are illustrative. Add authentication, role-based permissions, audit logs, database migrations, backups, secure secrets management, concurrency controls and jurisdiction-specific tax rules before real business use.
