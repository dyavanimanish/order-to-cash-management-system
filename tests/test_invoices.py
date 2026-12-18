from datetime import date, timedelta
import pytest
from database.models import Customer, Product, Invoice
from modules.orders import create_order
from modules.invoices import create_invoice
from modules.payments import record_payment

def test_invoice_and_payment(db):
    c = Customer(name="Test", email="test@example.com")
    p = Product(sku="T1", name="Item", unit_price=100, stock_qty=10, reorder_level=1)
    db.add_all([c, p]); db.commit()
    order = create_order(db, c.id, [{"product_id": p.id, "quantity": 2}])
    inv = create_invoice(db, order.id, tax_rate=5)
    assert float(inv.total) == 210
    record_payment(db, inv.id, 210)
    db.refresh(inv)
    assert inv.status == "Paid"

def test_overpayment_rejected(db):
    c = Customer(name="Test", email="test@example.com")
    p = Product(sku="T1", name="Item", unit_price=100, stock_qty=10, reorder_level=1)
    db.add_all([c, p]); db.commit()
    order = create_order(db, c.id, [{"product_id": p.id, "quantity": 1}])
    inv = create_invoice(db, order.id)
    with pytest.raises(ValueError):
        record_payment(db, inv.id, 101)
