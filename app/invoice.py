from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from database.db import get_connection


def get_shop_details():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT shop_name, address, phone, gstin, drug_license, footer_note
        FROM shop_profile
        WHERE id = 1
    """)

    row = cur.fetchone()
    conn.close()

    if not row:
        return {
            "shop_name": "Medical Store",
            "address": "",
            "phone": "",
            "gstin": "",
            "drug_license": "",
            "footer_note": "Thank you for visiting."
        }

    return {
        "shop_name": row[0] or "Medical Store",
        "address": row[1] or "",
        "phone": row[2] or "",
        "gstin": row[3] or "",
        "drug_license": row[4] or "",
        "footer_note": row[5] or "Thank you for visiting."
    }


def generate_invoice(
    invoice_no,
    customer_name,
    phone,
    items,
    subtotal,
    gst,
    discount,
    total,
    paid,
    pending
):
    shop = get_shop_details()

    Path("bills").mkdir(exist_ok=True)
    file_path = f"bills/{invoice_no}.pdf"

    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4

    y = height - 40

    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, y, shop["shop_name"].upper())

    y -= 18
    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, y, shop["address"])

    y -= 15
    c.drawCentredString(width / 2, y, f"Phone: {shop['phone']}")

    if shop["gstin"]:
        y -= 15
        c.drawCentredString(width / 2, y, f"GSTIN: {shop['gstin']}")

    if shop["drug_license"]:
        y -= 15
        c.drawCentredString(width / 2, y, f"Drug License: {shop['drug_license']}")

    y -= 25
    c.line(30, y, 560, y)

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, y, f"Invoice No: {invoice_no}")
    c.drawString(340, y, f"Customer: {customer_name}")

    y -= 18
    c.setFont("Helvetica", 10)
    c.drawString(40, y, f"Phone: {phone}")

    y -= 25
    c.line(30, y, 560, y)

    y -= 20
    c.setFont("Helvetica-Bold", 10)
    c.drawString(35, y, "No")
    c.drawString(60, y, "Medicine")
    c.drawString(250, y, "Batch")
    c.drawString(315, y, "Qty")
    c.drawString(360, y, "Rate")
    c.drawString(420, y, "GST")
    c.drawString(485, y, "Amount")

    y -= 15
    c.line(30, y, 560, y)

    c.setFont("Helvetica", 9)

    for index, item in enumerate(items, start=1):
        y -= 20

        if y < 120:
            c.showPage()
            y = height - 50

        c.drawString(35, y, str(index))
        c.drawString(60, y, str(item["name"])[:28])
        c.drawString(250, y, str(item.get("batch", ""))[:10])
        c.drawString(320, y, str(item["qty"]))
        c.drawString(360, y, f"{item['rate']:.2f}")
        c.drawString(425, y, f"{item['gst']}%")
        c.drawString(485, y, f"{item['line_total']:.2f}")

    y -= 25
    c.line(30, y, 560, y)

    y -= 20
    c.setFont("Helvetica", 10)
    c.drawString(360, y, f"Subtotal: Rs. {subtotal:.2f}")

    y -= 18
    c.drawString(360, y, f"GST: Rs. {gst:.2f}")

    y -= 18
    c.drawString(360, y, f"Discount: Rs. {discount:.2f}")

    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(360, y, f"Grand Total: Rs. {total:.2f}")

    y -= 22
    c.setFont("Helvetica", 10)
    c.drawString(360, y, f"Paid: Rs. {paid:.2f}")

    y -= 18
    c.drawString(360, y, f"Pending: Rs. {pending:.2f}")

    y -= 45
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(40, y, shop["footer_note"])

    c.save()
    return file_path