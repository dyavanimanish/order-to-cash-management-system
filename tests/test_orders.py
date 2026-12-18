import pytest
from database.models import Customer, Product
from modules.orders import create_order, order_total

def test_create_order_reduces_stock(db):
    c = Customer(name="Test", email="test@example.com")
    p = Product(sku="T1", name="Test item", unit_price=10, stock_qty=5, reorder_level=1)
    db.add_all([c, p]); db.commit()
    order = create_order(db, c.id, [{"product_id": p.id, "quantity": 2}])
    assert p.stock_qty == 3
    assert order_total(order) == 20

def test_reject_insufficient_stock(db):
    c = Customer(name="Test", email="test@example.com")
    p = Product(sku="T1", name="Test item", unit_price=10, stock_qty=1, reorder_level=1)
    db.add_all([c, p]); db.commit()
    with pytest.raises(ValueError):
        create_order(db, c.id, [{"product_id": p.id, "quantity": 2}])
