"""Rule-based business assistant starter; no external AI API is required."""
from analytics.business_reports import business_summary
from modules.inventory import low_stock_products
from database.models import Invoice, Order

def answer_business_question(db, question):
    q = question.lower()
    summary = business_summary(db)
    if any(word in q for word in ("revenue", "sales", "order value")):
        return f"There are {summary['orders']} orders with a recorded order value of {summary['order_value']:,.2f}."
    if any(word in q for word in ("stock", "inventory", "reorder")):
        items = low_stock_products(db)
        if not items:
            return "No products are currently at or below their reorder level."
        return "Low-stock products: " + ", ".join(f"{p.name} ({p.stock_qty} left; reorder at {p.reorder_level})" for p in items)
    if any(word in q for word in ("payment", "cash", "collected")):
        return f"Recorded payments total {summary['cash_received']:,.2f}."
    if any(word in q for word in ("delay", "overdue", "shipment")):
        delayed = db.query(Order).filter(Order.status.notin_(["Delivered", "Cancelled"])).count()
        return f"There are {delayed} orders not yet delivered or cancelled. This is not the same as confirmed late shipments."
    if "invoice" in q:
        unpaid = db.query(Invoice).filter(Invoice.status != "Paid").count()
        return f"There are {unpaid} invoices that are not fully paid."
    return "I can summarize sales, inventory, payments, invoices and open orders. Try asking: 'Which products are low in stock?'"
