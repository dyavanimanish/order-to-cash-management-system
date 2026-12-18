import pytest
from database.models import Product
from modules.inventory import adjust_stock

def test_stock_adjustment(db):
    p = Product(sku="T1", name="Item", unit_price=5, stock_qty=3, reorder_level=1)
    db.add(p); db.commit()
    adjust_stock(db, p.id, 4)
    assert p.stock_qty == 7

def test_stock_cannot_go_negative(db):
    p = Product(sku="T1", name="Item", unit_price=5, stock_qty=3, reorder_level=1)
    db.add(p); db.commit()
    with pytest.raises(ValueError):
        adjust_stock(db, p.id, -4)
