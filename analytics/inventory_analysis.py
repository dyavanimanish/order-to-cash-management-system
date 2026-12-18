import pandas as pd
from database.models import Product

def inventory_frame(db):
    products = db.query(Product).order_by(Product.name).all()
    return pd.DataFrame([{"SKU": p.sku, "Product": p.name, "Stock": p.stock_qty,
                          "Reorder level": p.reorder_level, "Unit price": float(p.unit_price),
                          "Stock value": p.stock_qty * float(p.unit_price),
                          "Low stock": p.stock_qty <= p.reorder_level} for p in products])
