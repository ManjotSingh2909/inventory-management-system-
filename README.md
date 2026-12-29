# Stockly — Inventory Management System

A multi-page Flask + MySQL inventory website with a modern responsive dashboard.

## Pages
- Dashboard: inventory KPIs, recent movements, low-stock alerts
- Products: add, search and delete products
- Stock movements: record stock IN / OUT with quantity validation
- Suppliers: view and add suppliers
- Reports: inventory value grouped by category

## Setup
1. Install Python 3.10+ and MySQL.
2. Create a virtual environment:
   `python -m venv venv`
3. Activate it and install packages:
   `pip install -r requirements.txt`
4. Open `app.py` and replace `YOUR_MYSQL_PASSWORD` with your MySQL password.
5. Run `schema.sql` in MySQL Workbench (or MySQL command line).
6. Start the website:
   `python app.py`
7. Open `http://127.0.0.1:5000`

For production, change the Flask secret key, disable debug mode, validate inputs more extensively, and use environment variables for database credentials.
