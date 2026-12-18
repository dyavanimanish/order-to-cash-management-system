from database.models import Customer

def create_customer(db, name, email, phone="", address=""):
    if not name.strip() or not email.strip():
        raise ValueError("Customer name and email are required.")
    if db.query(Customer).filter_by(email=email.strip().lower()).first():
        raise ValueError("A customer with this email already exists.")
    obj = Customer(name=name.strip(), email=email.strip().lower(), phone=phone.strip(), address=address.strip())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def list_customers(db):
    return db.query(Customer).order_by(Customer.name).all()
