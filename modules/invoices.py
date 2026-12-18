from datetime import date, timedelta
from database.models import Invoice, Order

def create_invoice(db, order_id, tax_rate=0.0, due_days=30):
    order = db.get(Order, order_id)
    if not order:
        raise ValueError("Order not found.")
    if order.invoice:
        raise ValueError("An invoice already exists for this order.")
    if order.status == "Cancelled":
        raise ValueError("Cannot invoice a cancelled order.")
    subtotal = sum(float(i.unit_price) * i.quantity for i in order.items)
    tax = round(subtotal * float(tax_rate) / 100, 2)
    invoice = Invoice(order_id=order.id, invoice_date=date.today(),
                      due_date=date.today()+timedelta(days=int(due_days)),
                      subtotal=subtotal, tax_rate=tax_rate, tax_amount=tax,
                      total=subtotal+tax, status="Unpaid")
    db.add(invoice); db.commit(); db.refresh(invoice)
    return invoice

def refresh_invoice_status(db, invoice):
    paid = sum(float(p.amount) for p in invoice.payments)
    if paid >= float(invoice.total):
        invoice.status = "Paid"
    elif paid > 0:
        invoice.status = "Partially Paid"
    else:
        invoice.status = "Overdue" if invoice.due_date < date.today() else "Unpaid"
    db.commit()
    return invoice
