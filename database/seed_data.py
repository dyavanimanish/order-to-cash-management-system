"""Create tables and insert small demo data on an empty database."""
from datetime import date, timedelta
from database.connection import init_db, get_session
from database.models import Customer, Product

def seed():
    init_db()
    with get_session() as db:
        if db.query(Customer).first():
            print("Database already contains data; seed skipped.")
            return
        customers = [
            Customer(name="Aarav Retailers", email="aarav@example.com", phone="9876500001", address="Indore, Madhya Pradesh"),
            Customer(name="North Star Stores", email="northstar@example.com", phone="9876500002", address="Bhopal, Madhya Pradesh"),
            Customer(name="City Mart", email="citymart@example.com", phone="9876500003", address="Ujjain, Madhya Pradesh"),
        ]
        products = [
            Product(sku="SKU-1001", name="Notebook Pack", unit_price=120, stock_qty=120, reorder_level=20),
            Product(sku="SKU-1002", name="Ball Pen Box", unit_price=250, stock_qty=75, reorder_level=15),
            Product(sku="SKU-1003", name="Printer Paper", unit_price=320, stock_qty=12, reorder_level=20),
            Product(sku="SKU-1004", name="Desk Organizer", unit_price=450, stock_qty=40, reorder_level=8),
        ]
        db.add_all(customers + products)
        db.commit()
    print("Sample customers and products inserted.")

if __name__ == "__main__":
    seed()
