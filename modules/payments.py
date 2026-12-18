from database.models import Invoice, Payment
from modules.invoices import refresh_invoice_status

def record_payment(db, invoice_id, amount, method="Bank transfer", reference=""):
    invoice = db.get(Invoice, invoice_id)
    if not invoice:
        raise ValueError("Invoice not found.")
    amount = round(float(amount), 2)
    if amount <= 0:
        raise ValueError("Payment amount must be positive.")
    already_paid = sum(float(p.amount) for p in invoice.payments)
    if already_paid + amount > float(invoice.total) + 0.001:
        raise ValueError("Payment exceeds the outstanding invoice balance.")
    payment = Payment(invoice=invoice, amount=amount, method=method, reference=reference)
    db.add(payment); db.flush()
    refresh_invoice_status(db, invoice)
    db.refresh(payment)
    return payment
