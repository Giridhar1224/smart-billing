import os
from datetime import datetime

from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors


def generate_invoice(cart_items, subtotal, gst_rate, gst_amount,
                     grand_total, customer_name, mobile):

    os.makedirs("invoices", exist_ok=True)

    invoice_number = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"invoices/invoice_{invoice_number}.pdf"

    # 80mm thermal receipt width
    width = 80 * mm
    margin = 5 * mm

    # Calculate receipt height based on the number of products
    height = (100 + len(cart_items) * 22) * mm

    pdf = canvas.Canvas(filename, pagesize=(width, height))
    pdf.setTitle("GURU GROCERY STORE Invoice")
    # Only 5 diagonal watermarks
    pdf.saveState()
    pdf.setFont("Helvetica-Bold", 12)
    pdf.setFillColorRGB(0.75, 0.75, 0.75)
    pdf.setFillAlpha(0.13)

    positions = [
    (width * 0.25, height * 0.78),
    (width * 0.75, height * 0.62),
    (width * 0.25, height * 0.46),
    (width * 0.75, height * 0.30),
    (width * 0.25, height * 0.14)
    ]

    for x, y in positions:
      pdf.saveState()
      pdf.translate(x, y)
      pdf.rotate(35)
      pdf.drawCentredString(0, 0, "GURU STORES")
      pdf.restoreState()

    pdf.restoreState()
    y = height - 8 * mm

    # Shop heading
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawCentredString(width / 2, y, "GURU GROCERY STORE")
    y -= 6 * mm

    pdf.setFont("Helvetica", 8)
    pdf.drawCentredString(width / 2, y, "CUSTOMER BILL")
    y -= 5 * mm

    pdf.setStrokeColor(colors.black)
    pdf.line(margin, y, width - margin, y)
    y -= 5 * mm

    # Invoice details
    pdf.setFont("Helvetica", 8)
    pdf.drawString(margin, y, f"Bill No: {invoice_number}")
    y -= 4 * mm

    pdf.drawString(
        margin, y,
        f"Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}"
    )
    y -= 4 * mm

    pdf.drawString(margin, y, f"Customer: {customer_name or 'Walk-in'}")
    y -= 4 * mm

    pdf.drawString(margin, y, f"Mobile: {mobile or '-'}")
    y -= 5 * mm

    pdf.line(margin, y, width - margin, y)
    y -= 5 * mm

    # Product table heading
    pdf.setFont("Helvetica-Bold", 8)
    pdf.drawString(margin, y, "ITEM")
    pdf.drawRightString(width - margin, y, "AMOUNT")
    y -= 5 * mm

    pdf.line(margin, y, width - margin, y)
    y -= 5 * mm

    # Product details
    pdf.setFont("Helvetica", 8)

    for item in cart_items:
        name = str(item["name"])
        price = float(item["price"])
        quantity = int(item["quantity"])
        total = float(item["total"])

        # Product name
        pdf.drawString(margin, y, name[:30])
        y -= 4 * mm

        # Price x quantity and total
        pdf.drawString(
            margin, y,
            f"Rs. {price:.2f} x {quantity}"
        )
        pdf.drawRightString(
            width - margin, y,
            f"Rs. {total:.2f}"
        )
        y -= 6 * mm

    pdf.line(margin, y, width - margin, y)
    y -= 6 * mm

    # Bill summary
    pdf.setFont("Helvetica", 8)
    pdf.drawString(margin, y, "Subtotal")
    pdf.drawRightString(width - margin, y, f"Rs. {subtotal:.2f}")
    y -= 5 * mm

    pdf.drawString(margin, y, f"GST ({gst_rate}%)")
    pdf.drawRightString(width - margin, y, f"Rs. {gst_amount:.2f}")
    y -= 6 * mm

    pdf.line(margin, y, width - margin, y)
    y -= 6 * mm

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(margin, y, "GRAND TOTAL")
    pdf.drawRightString(width - margin, y, f"Rs. {grand_total:.2f}")
    y -= 9 * mm

    pdf.line(margin, y, width - margin, y)
    y -= 7 * mm

    # Footer
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawCentredString(width / 2, y, "THANK YOU!")
    y -= 5 * mm

    pdf.setFont("Helvetica", 8)
    pdf.drawCentredString(width / 2, y, "VISIT AGAIN!")

    pdf.save()

    return filename