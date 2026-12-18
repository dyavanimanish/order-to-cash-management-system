"""Optional REST API for read-only customer/order information and order creation."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from database.connection import init_db, SessionLocal
from database.models import Customer, Product, Order
from modules.orders import create_order

app = FastAPI(title="Order-to-Cash API", version="1.0.0")

@app.on_event("startup")
def startup():
    init_db()

class OrderLine(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class OrderRequest(BaseModel):
    customer_id: int
    items: list[OrderLine]
    notes: str = ""

@app.get("/customers")
def customers():
    with SessionLocal() as db:
        return [{"id": c.id, "name": c.name, "email": c.email} for c in db.query(Customer).all()]

@app.get("/products")
def products():
    with SessionLocal() as db:
        return [{"id": p.id, "sku": p.sku, "name": p.name, "stock": p.stock_qty,
                 "unit_price": float(p.unit_price)} for p in db.query(Product).all()]

@app.get("/orders")
def orders():
    with SessionLocal() as db:
        return [{"id": o.id, "customer": o.customer.name, "status": o.status,
                 "date": o.order_date.isoformat()} for o in db.query(Order).all()]

@app.post("/orders")
def new_order(payload: OrderRequest):
    with SessionLocal() as db:
        try:
            order = create_order(db, payload.customer_id,
                                 [line.model_dump() for line in payload.items], payload.notes)
            return {"id": order.id, "status": order.status}
        except ValueError as exc:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(exc))
