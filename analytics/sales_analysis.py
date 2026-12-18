import pandas as pd
from database.models import Order, OrderItem, Invoice, Payment

def sales_frame(db):
    rows = db.query(Order, Invoice).outerjoin(Invoice, Invoice.order_id == Order.id).all()
    data = []
    for order, invoice in rows:
        data.append({"order_id": order.id, "order_date": order.order_date,
                     "customer": order.customer.name, "status": order.status,
                     "order_value": sum(float(x.unit_price)*x.quantity for x in order.items),
                     "invoice_total": float(invoice.total) if invoice else 0,
                     "invoice_status": invoice.status if invoice else "Not invoiced"})
    return pd.DataFrame(data)

def payment_summary(db):
    payments = db.query(Payment).all()
    return sum(float(p.amount) for p in payments)
