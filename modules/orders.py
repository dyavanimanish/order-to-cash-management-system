from database.models import Order, OrderItem, Product

def create_order(db, customer_id, items, notes=""):
    """items is a list of {'product_id': int, 'quantity': int}."""
    if not items:
        raise ValueError("An order must contain at least one item.")
    order = Order(customer_id=customer_id, notes=notes, status="Pending")
    db.add(order)
    db.flush()
    for row in items:
        qty = int(row["quantity"])
        product = db.get(Product, int(row["product_id"]))
        if product is None or not product.active:
            raise ValueError("A selected product is unavailable.")
        if qty <= 0:
            raise ValueError("Quantity must be greater than zero.")
        if product.stock_qty < qty:
            raise ValueError(f"Insufficient stock for {product.name}.")
        product.stock_qty -= qty
        order.items.append(OrderItem(product_id=product.id, quantity=qty, unit_price=product.unit_price))
    db.commit()
    db.refresh(order)
    return order

def set_order_status(db, order_id, status):
    allowed = {"Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled"}
    if status not in allowed:
        raise ValueError("Invalid order status.")
    order = db.get(Order, order_id)
    if not order:
        raise ValueError("Order not found.")
    if status == "Cancelled" and order.status != "Cancelled":
        if order.invoice and order.invoice.status == "Paid":
            raise ValueError("A paid order cannot be cancelled in this demo.")
        for item in order.items:
            item.product.stock_qty += item.quantity
    order.status = status
    db.commit()
    return order

def order_total(order):
    return sum(float(i.unit_price) * i.quantity for i in order.items)
