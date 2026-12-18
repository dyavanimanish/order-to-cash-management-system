from database.models import Order, ReturnRecord, Product

def register_return(db, order_id, product_id, quantity, reason, restock=True):
    order = db.get(Order, order_id)
    product = db.get(Product, product_id)
    quantity = int(quantity)
    if not order or not product:
        raise ValueError("Order or product not found.")
    ordered_qty = sum(i.quantity for i in order.items if i.product_id == product_id)
    prior_qty = sum(r.quantity for r in db.query(ReturnRecord).filter_by(order_id=order_id, product_id=product_id).all())
    if quantity <= 0 or quantity + prior_qty > ordered_qty:
        raise ValueError("Return quantity exceeds the unreturned quantity.")
    record = ReturnRecord(order_id=order_id, product_id=product_id, quantity=quantity,
                          reason=reason, restocked=bool(restock))
    if restock:
        product.stock_qty += quantity
    db.add(record); db.commit(); db.refresh(record)
    return record
