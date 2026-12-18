from database.models import Product

def adjust_stock(db, product_id, quantity_delta):
    product = db.get(Product, product_id)
    if product is None:
        raise ValueError("Product not found.")
    new_qty = product.stock_qty + int(quantity_delta)
    if new_qty < 0:
        raise ValueError(f"Insufficient stock for {product.name}. Available: {product.stock_qty}.")
    product.stock_qty = new_qty
    db.commit()
    return product

def low_stock_products(db):
    return db.query(Product).filter(Product.active.is_(True), Product.stock_qty <= Product.reorder_level).all()
