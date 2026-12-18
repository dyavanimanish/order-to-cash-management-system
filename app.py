"""Streamlit UI for the Order-to-Cash learning project."""
from datetime import date, timedelta
import pandas as pd
import plotly.express as px
import streamlit as st

from database.connection import init_db, get_session
from database.seed_data import seed
from database.models import Customer, Product, Order, Invoice, Payment, Shipment
from modules.customers import create_customer
from modules.orders import create_order, set_order_status, order_total
from modules.inventory import adjust_stock, low_stock_products
from modules.invoices import create_invoice
from modules.payments import record_payment
from modules.shipping import create_shipment, mark_delivered
from modules.returns import register_return
from analytics.sales_analysis import sales_frame
from analytics.inventory_analysis import inventory_frame
from analytics.business_reports import business_summary
from ai_assistant.assistant import answer_business_question

st.set_page_config(page_title="Order-to-Cash System", page_icon="📦", layout="wide")
init_db()
seed()

def money(value):
    return f"₹{float(value):,.2f}"

st.sidebar.title("📦 Order-to-Cash")
page = st.sidebar.radio("Navigation", [
    "Dashboard", "Customers", "Products & Inventory", "Orders",
    "Invoices & Payments", "Shipping", "Returns", "Business Assistant"
])
st.sidebar.caption("Python-first educational MVP")

with get_session() as db:
    if page == "Dashboard":
        st.title("Order-to-Cash Dashboard")
        s = business_summary(db)
        cols = st.columns(4)
        cols[0].metric("Orders", s["orders"])
        cols[1].metric("Order value", money(s["order_value"]))
        cols[2].metric("Payments received", money(s["cash_received"]))
        cols[3].metric("Low-stock products", s["low_stock_count"])
        sales = sales_frame(db)
        if not sales.empty:
            left, right = st.columns(2)
            with left:
                st.subheader("Order value by status")
                chart = sales.groupby("status", as_index=False)["order_value"].sum()
                st.plotly_chart(px.bar(chart, x="status", y="order_value"), use_container_width=True)
            with right:
                st.subheader("Orders by date")
                daily = sales.groupby("order_date", as_index=False).size()
                st.plotly_chart(px.line(daily, x="order_date", y="size", markers=True), use_container_width=True)
            st.subheader("Recent orders")
            st.dataframe(sales.sort_values("order_id", ascending=False).head(10), use_container_width=True)
        st.subheader("Low-stock alerts")
        low = low_stock_products(db)
        if low:
            st.warning(", ".join(f"{p.name}: {p.stock_qty} left (reorder at {p.reorder_level})" for p in low))
        else:
            st.success("No low-stock products.")

    elif page == "Customers":
        st.title("Customer Management")
        with st.form("customer_form"):
            name = st.text_input("Customer name")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
            address = st.text_area("Address")
            submitted = st.form_submit_button("Add customer")
        if submitted:
            try:
                create_customer(db, name, email, phone, address)
                st.success("Customer created.")
                st.rerun()
            except ValueError as e:
                st.error(str(e))
        customers = db.query(Customer).order_by(Customer.id.desc()).all()
        st.dataframe([{"ID": c.id, "Name": c.name, "Email": c.email, "Phone": c.phone, "Address": c.address} for c in customers], use_container_width=True)

    elif page == "Products & Inventory":
        st.title("Products & Inventory")
        with st.expander("Add product"):
            with st.form("product_form"):
                sku = st.text_input("SKU")
                pname = st.text_input("Product name")
                price = st.number_input("Unit price (₹)", min_value=0.01, value=100.0)
                stock = st.number_input("Opening stock", min_value=0, step=1)
                reorder = st.number_input("Reorder level", min_value=0, step=1, value=5)
                add_product = st.form_submit_button("Save product")
            if add_product:
                if not sku.strip() or not pname.strip():
                    st.error("SKU and product name are required.")
                elif db.query(Product).filter_by(sku=sku.strip()).first():
                    st.error("SKU already exists.")
                else:
                    db.add(Product(sku=sku.strip(), name=pname.strip(), unit_price=price, stock_qty=stock, reorder_level=reorder))
                    db.commit(); st.success("Product saved."); st.rerun()
        products = db.query(Product).order_by(Product.name).all()
        st.dataframe(inventory_frame(db), use_container_width=True)
        with st.form("stock_form"):
            st.subheader("Manual stock adjustment")
            selected = st.selectbox("Product", products, format_func=lambda p: f"{p.sku} — {p.name}") if products else None
            delta = st.number_input("Quantity change (+ receipt / - correction)", step=1, value=1)
            adjust = st.form_submit_button("Adjust stock")
        if adjust and selected:
            try:
                adjust_stock(db, selected.id, int(delta)); st.success("Stock updated."); st.rerun()
            except ValueError as e:
                st.error(str(e))

    elif page == "Orders":
        st.title("Order Management")
        customers = db.query(Customer).order_by(Customer.name).all()
        products = db.query(Product).filter_by(active=True).order_by(Product.name).all()
        if not customers or not products:
            st.info("Add at least one customer and product first.")
        else:
            with st.form("order_form"):
                customer = st.selectbox("Customer", customers, format_func=lambda c: c.name)
                selected_products = st.multiselect("Products", products, format_func=lambda p: f"{p.name} (stock {p.stock_qty})")
                quantities = {}
                for p in selected_products:
                    quantities[p.id] = st.number_input(f"Quantity — {p.name}", min_value=1, max_value=max(1, p.stock_qty), value=1, key=f"qty_{p.id}")
                notes = st.text_input("Order notes")
                submit_order = st.form_submit_button("Create order and reserve stock")
            if submit_order:
                try:
                    order = create_order(db, customer.id, [{"product_id": pid, "quantity": int(q)} for pid, q in quantities.items()], notes)
                    st.success(f"Order #{order.id} created.")
                    st.rerun()
                except ValueError as e:
                    db.rollback(); st.error(str(e))
        st.subheader("Orders")
        for o in db.query(Order).order_by(Order.id.desc()).all():
            total = order_total(o)
            with st.expander(f"Order #{o.id} · {o.customer.name} · {o.status} · {money(total)}"):
                st.write("Items:", ", ".join(f"{i.product.name} × {i.quantity}" for i in o.items))
                new_status = st.selectbox("Update status", ["Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled"], index=["Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled"].index(o.status), key=f"status_{o.id}")
                if st.button("Save status", key=f"save_status_{o.id}"):
                    try:
                        set_order_status(db, o.id, new_status); st.success("Status updated."); st.rerun()
                    except ValueError as e:
                        st.error(str(e))

    elif page == "Invoices & Payments":
        st.title("Invoices & Payments")
        uninvoiced = db.query(Order).filter(Order.invoice == None, Order.status != "Cancelled").all()
        if uninvoiced:
            with st.form("invoice_form"):
                order = st.selectbox("Order to invoice", uninvoiced, format_func=lambda o: f"Order #{o.id} — {o.customer.name}")
                tax = st.number_input("Illustrative tax rate (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.5)
                due = st.number_input("Payment terms (days)", min_value=0, max_value=365, value=30)
                create_inv = st.form_submit_button("Generate invoice")
            if create_inv:
                try:
                    inv = create_invoice(db, order.id, tax, due); st.success(f"Invoice #{inv.id} created."); st.rerun()
                except ValueError as e:
                    st.error(str(e))
        invoices = db.query(Invoice).order_by(Invoice.id.desc()).all()
        if invoices:
            st.dataframe([{"Invoice": i.id, "Order": i.order_id, "Customer": i.order.customer.name, "Date": i.invoice_date, "Due": i.due_date, "Total": float(i.total), "Status": i.status, "Paid": sum(float(p.amount) for p in i.payments)} for i in invoices], use_container_width=True)
            from reports.invoice_pdf import generate_invoice_pdf
            selected_pdf_invoice = st.selectbox("Select invoice to export", invoices, format_func=lambda i: f"Invoice #{i.id} — {i.order.customer.name}", key="pdf_invoice")
            if st.button("Generate invoice PDF"):
                pdf_path = generate_invoice_pdf(selected_pdf_invoice, f"reports/invoice_{selected_pdf_invoice.id}.pdf")
                st.download_button("Download PDF", data=pdf_path.read_bytes(), file_name=pdf_path.name, mime="application/pdf")
            open_invoices = [i for i in invoices if i.status != "Paid"]
            if open_invoices:
                with st.form("payment_form"):
                    inv = st.selectbox("Invoice", open_invoices, format_func=lambda i: f"#{i.id} — balance ₹{float(i.total)-sum(float(p.amount) for p in i.payments):,.2f}")
                    balance = float(inv.total) - sum(float(p.amount) for p in inv.payments)
                    amount = st.number_input("Payment amount (₹)", min_value=0.01, max_value=max(0.01, balance), value=max(0.01, balance))
                    method = st.selectbox("Method", ["Bank transfer", "UPI", "Cash", "Card", "Cheque"])
                    ref = st.text_input("Payment reference")
                    pay = st.form_submit_button("Record payment")
                if pay:
                    try:
                        record_payment(db, inv.id, amount, method, ref); st.success("Payment recorded."); st.rerun()
                    except ValueError as e:
                        st.error(str(e))
        else:
            st.info("No invoices yet. Create an order, then generate an invoice.")

    elif page == "Shipping":
        st.title("Shipping & Delivery")
        shippable = db.query(Order).filter(Order.status.in_(["Pending", "Confirmed", "Processing"])).all()
        with st.form("shipment_form"):
            order = st.selectbox("Order", shippable, format_func=lambda o: f"Order #{o.id} — {o.customer.name}") if shippable else None
            carrier = st.text_input("Carrier", value="Demo Logistics")
            tracking = st.text_input("Tracking number")
            expected = st.date_input("Expected delivery", value=date.today()+timedelta(days=3))
            create_ship = st.form_submit_button("Create shipment")
        if create_ship:
            if order:
                create_shipment(db, order.id, carrier, tracking, expected); st.success("Shipment created."); st.rerun()
            else:
                st.error("No eligible orders available.")
        shipments = db.query(Shipment).order_by(Shipment.id.desc()).all()
        for ship in shipments:
            st.write(f"Shipment #{ship.id} · Order #{ship.order_id} · {ship.status} · Expected {ship.expected_date} · Tracking {ship.tracking_number}")
            if ship.status != "Delivered" and st.button(f"Mark shipment #{ship.id} delivered", key=f"del_{ship.id}"):
                mark_delivered(db, ship.id); st.success("Marked delivered."); st.rerun()

    elif page == "Returns":
        st.title("Returns Management")
        orders = db.query(Order).filter(Order.status != "Cancelled").all()
        with st.form("return_form"):
            order = st.selectbox("Order", orders, format_func=lambda o: f"Order #{o.id} — {o.customer.name}") if orders else None
            item_products = [i.product for i in order.items] if order else []
            product = st.selectbox("Product", item_products, format_func=lambda p: p.name) if item_products else None
            qty = st.number_input("Return quantity", min_value=1, step=1)
            reason = st.text_input("Reason")
            restock = st.checkbox("Return items to available stock", value=True)
            save_return = st.form_submit_button("Register return")
        if save_return:
            if order and product:
                try:
                    register_return(db, order.id, product.id, qty, reason, restock); st.success("Return registered."); st.rerun()
                except ValueError as e:
                    st.error(str(e))
            else:
                st.error("Select an order with at least one item.")
        st.subheader("Return history")
        st.dataframe([{"Return": r.id, "Order": r.order_id, "Product": r.product_id, "Qty": r.quantity, "Reason": r.reason, "Restocked": r.restocked, "Date": r.return_date} for r in db.query(__import__("database.models", fromlist=["ReturnRecord"]).ReturnRecord).order_by(__import__("database.models", fromlist=["ReturnRecord"]).ReturnRecord.id.desc()).all()], use_container_width=True)

    elif page == "Business Assistant":
        st.title("Business Assistant")
        st.caption("Rule-based demo assistant. It does not send business data to an external AI service.")
        question = st.text_input("Ask a question", placeholder="Which products are low in stock?")
        if st.button("Ask") and question.strip():
            st.info(answer_business_question(db, question))
