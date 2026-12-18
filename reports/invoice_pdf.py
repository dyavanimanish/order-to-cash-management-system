"""Create a simple PDF invoice using ReportLab."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

def generate_invoice_pdf(invoice, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    order = invoice.order
    customer = order.customer
    story = [
        Paragraph("Order-to-Cash System", styles["Title"]),
        Paragraph(f"Invoice #{invoice.id}", styles["Heading2"]),
        Paragraph(f"Customer: {customer.name}", styles["Normal"]),
        Paragraph(f"Email: {customer.email}", styles["Normal"]),
        Paragraph(f"Invoice date: {invoice.invoice_date} | Due date: {invoice.due_date}", styles["Normal"]),
        Spacer(1, 16),
    ]
    data = [["Product", "SKU", "Quantity", "Unit price", "Line total"]]
    for item in order.items:
        data.append([item.product.name, item.product.sku, item.quantity,
                     f"INR {float(item.unit_price):,.2f}",
                     f"INR {float(item.unit_price)*item.quantity:,.2f}"])
    data.extend([
        ["", "", "", "Subtotal", f"INR {float(invoice.subtotal):,.2f}"],
        ["", "", "", f"Tax ({float(invoice.tax_rate):g}%)", f"INR {float(invoice.tax_amount):,.2f}"],
        ["", "", "", "Total", f"INR {float(invoice.total):,.2f}"],
    ])
    table = Table(data, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.whitesmoke),
        ("FONTNAME", (3, -1), (-1, -1), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(table)
    story.append(Spacer(1, 18))
    story.append(Paragraph("This is a demonstration invoice for a learning project.", styles["Italic"]))
    SimpleDocTemplate(str(output_path), pagesize=A4).build(story)
    return output_path
