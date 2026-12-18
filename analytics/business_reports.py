from analytics.sales_analysis import sales_frame, payment_summary
from analytics.inventory_analysis import inventory_frame

def business_summary(db):
    sales = sales_frame(db)
    inventory = inventory_frame(db)
    return {
        "orders": len(sales),
        "order_value": float(sales["order_value"].sum()) if not sales.empty else 0.0,
        "cash_received": payment_summary(db),
        "low_stock_count": int(inventory["Low stock"].sum()) if not inventory.empty else 0,
        "inventory_value": float(inventory["Stock value"].sum()) if not inventory.empty else 0.0,
    }
