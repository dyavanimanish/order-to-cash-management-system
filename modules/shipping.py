from datetime import date
from database.models import Order, Shipment
from modules.orders import set_order_status

def create_shipment(db, order_id, carrier, tracking_number, expected_date):
    order = db.get(Order, order_id)
    if not order:
        raise ValueError("Order not found.")
    if order.status == "Cancelled":
        raise ValueError("Cannot ship a cancelled order.")
    shipment = Shipment(order_id=order_id, carrier=carrier, tracking_number=tracking_number,
                        expected_date=expected_date, status="Dispatched")
    db.add(shipment)
    order.status = "Shipped"
    db.commit(); db.refresh(shipment)
    return shipment

def mark_delivered(db, shipment_id, actual_date=None):
    shipment = db.get(Shipment, shipment_id)
    if not shipment:
        raise ValueError("Shipment not found.")
    shipment.actual_date = actual_date or date.today()
    shipment.status = "Delivered"
    order = db.get(Order, shipment.order_id)
    order.status = "Delivered"
    db.commit()
    return shipment
