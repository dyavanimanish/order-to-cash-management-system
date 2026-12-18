from modules.inventory import low_stock_products

def get_low_stock_alerts(db):
    return [{"sku": p.sku, "product": p.name, "stock": p.stock_qty,
             "reorder_level": p.reorder_level} for p in low_stock_products(db)]

if __name__ == "__main__":
    from database.connection import init_db, get_session
    init_db()
    with get_session() as db:
        for alert in get_low_stock_alerts(db):
            print(alert)
