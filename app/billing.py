from datetime import datetime
from pathlib import Path
import os
import platform
from app.whatsapp import open_whatsapp_message
import subprocess
from PyQt6.QtGui import QShortcut, QKeySequence

from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFrame, QCompleter
)
from PyQt6.QtCore import Qt
from database.db import get_connection
from app.invoice import generate_invoice


class BillingWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Pharmacy POS - New Invoice")
        self.setGeometry(80, 40, 1380, 760)

        self.items = []
        self.medicine_map = {}

        self.setup_ui()
        self.load_medicines()

    def setup_shortcuts(self):
        QShortcut(QKeySequence("F2"), self).activated.connect(self.focus_medicine_search)
        QShortcut(QKeySequence("F4"), self).activated.connect(self.add_item)
        QShortcut(QKeySequence("F6"), self).activated.connect(self.save_bill)
        QShortcut(QKeySequence("F8"), self).activated.connect(self.clear_bill)
        QShortcut(QKeySequence("Delete"), self).activated.connect(self.remove_selected_item)

        self.customer_name.returnPressed.connect(self.customer_phone.setFocus)
        self.customer_phone.returnPressed.connect(self.doctor_name.setFocus)
        self.doctor_name.returnPressed.connect(self.search.setFocus)
        self.search.returnPressed.connect(self.qty.setFocus)
        self.qty.returnPressed.connect(self.add_item)

    def focus_medicine_search(self):
        self.search.setFocus()
        self.search.selectAll()

    def remove_selected_item(self):
        selected_row = self.table.currentRow()

        if selected_row >= 0:
            self.remove_item(selected_row)

    def print_invoice_file(self, pdf_path):
        try:
            system_name = platform.system()

            if system_name == "Windows":
                os.startfile(pdf_path, "print")
            elif system_name == "Linux":
                subprocess.Popen(["xdg-open", pdf_path])
            elif system_name == "Darwin":
                subprocess.Popen(["open", pdf_path])

        except Exception as error:
            QMessageBox.warning(
                self,
                "Print Warning",
                f"Invoice saved, but print could not start automatically.\n\n{error}"
            )

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background: #f5f7fb;
                font-family: Arial;
                color: #1f2937;
            }

            QFrame {
                background: #ffffff;
                border: 1px solid #d9e2ef;
                border-radius: 12px;
            }

            QLabel {
                border: none;
            }

            QLineEdit, QComboBox {
                background: #ffffff;
                border: 1px solid #cfd8e3;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #2563eb;
            }

            QPushButton {
                border: none;
                border-radius: 8px;
                padding: 11px 16px;
                font-weight: bold;
                font-size: 14px;
            }

            QTableWidget {
                background: #ffffff;
                border: none;
                gridline-color: #e5e7eb;
                font-size: 13px;
            }

            QHeaderView::section {
                background: #eef4ff;
                color: #1e3a8a;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        main = QVBoxLayout(self)
        main.setContentsMargins(18, 18, 18, 18)
        main.setSpacing(14)

        header = QFrame()
        header.setFixedHeight(72)
        header.setStyleSheet("""
            QFrame {
                background: #12325c;
                border-radius: 14px;
            }
        """)

        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(22, 10, 22, 10)

        title_box = QVBoxLayout()

        title = QLabel("New Invoice")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")

        subtitle = QLabel("Create GST / Non-GST bills, manage payment and stock automatically")
        subtitle.setStyleSheet("color: #dbeafe; font-size: 13px;")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        self.invoice_date_label = QLabel(datetime.now().strftime("%d %b %Y, %I:%M %p"))
        self.invoice_date_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")

        header_layout.addLayout(title_box)
        header_layout.addStretch()
        header_layout.addWidget(self.invoice_date_label)

        main.addWidget(header)

        content = QHBoxLayout()
        content.setSpacing(14)

        left_panel = QVBoxLayout()
        left_panel.setSpacing(14)

        customer_card = QFrame()
        customer_layout = QVBoxLayout(customer_card)
        customer_layout.setContentsMargins(16, 14, 16, 14)

        section_title = QLabel("Customer Information")
        section_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0f2747;")
        customer_layout.addWidget(section_title)

        customer_row = QHBoxLayout()

        self.customer_name = QLineEdit()
        self.customer_name.setPlaceholderText("Customer / Patient Name")

        self.customer_phone = QLineEdit()
        self.customer_phone.setPlaceholderText("Mobile Number")

        self.doctor_name = QLineEdit()
        self.doctor_name.setPlaceholderText("Doctor Name")

        customer_row.addWidget(self.customer_name, 2)
        customer_row.addWidget(self.customer_phone, 1)
        customer_row.addWidget(self.doctor_name, 1)

        customer_layout.addLayout(customer_row)
        left_panel.addWidget(customer_card)

        medicine_card = QFrame()
        medicine_layout = QVBoxLayout(medicine_card)
        medicine_layout.setContentsMargins(16, 14, 16, 14)

        medicine_title_row = QHBoxLayout()

        medicine_title = QLabel("Add Medicine")
        medicine_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0f2747;")

        stock_hint = QLabel("Search by medicine name, company or batch")
        stock_hint.setStyleSheet("color: #64748b; font-size: 12px;")

        medicine_title_row.addWidget(medicine_title)
        medicine_title_row.addStretch()
        medicine_title_row.addWidget(stock_hint)

        medicine_layout.addLayout(medicine_title_row)

        medicine_row = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search medicine...")

        self.qty = QLineEdit()
        self.qty.setPlaceholderText("Qty")
        self.qty.setFixedWidth(90)

        add_btn = QPushButton("Add Item")
        add_btn.setStyleSheet("background: #2563eb; color: white;")
        add_btn.clicked.connect(self.add_item)

        medicine_row.addWidget(self.search, 4)
        medicine_row.addWidget(self.qty)
        medicine_row.addWidget(add_btn)

        medicine_layout.addLayout(medicine_row)
        left_panel.addWidget(medicine_card)

        items_card = QFrame()
        items_layout = QVBoxLayout(items_card)
        items_layout.setContentsMargins(16, 14, 16, 14)

        items_header = QHBoxLayout()

        items_title = QLabel("Invoice Items")
        items_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0f2747;")

        self.item_count = QLabel("0 items")
        self.item_count.setStyleSheet("color: #64748b; font-size: 13px;")

        items_header.addWidget(items_title)
        items_header.addStretch()
        items_header.addWidget(self.item_count)

        items_layout.addLayout(items_header)

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "#", "Medicine", "Batch", "Expiry", "MRP", "Qty", "GST", "Amount", "Action"
        ])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        items_layout.addWidget(self.table)
        left_panel.addWidget(items_card)

        content.addLayout(left_panel, 3)

        summary_card = QFrame()
        summary_card.setFixedWidth(380)
        summary_layout = QVBoxLayout(summary_card)
        summary_layout.setContentsMargins(18, 18, 18, 18)
        summary_layout.setSpacing(12)

        summary_title = QLabel("Invoice Summary")
        summary_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0f2747;")
        summary_layout.addWidget(summary_title)

        self.bill_type = QComboBox()
        self.bill_type.addItems(["GST Bill", "Non-GST Bill"])
        self.bill_type.currentTextChanged.connect(self.update_totals)
        summary_layout.addWidget(self.bill_type)

        self.subtotal_label = self.create_summary_label("Subtotal", "₹0.00")
        self.gst_label = self.create_summary_label("GST", "₹0.00")
        self.discount_label = self.create_summary_label("Discount", "-₹0.00")

        summary_layout.addWidget(self.subtotal_label)
        summary_layout.addWidget(self.gst_label)

        discount_row = QHBoxLayout()
        discount_text = QLabel("Extra Discount")
        discount_text.setStyleSheet("font-weight: bold; color: #475569;")

        self.extra_discount = QLineEdit()
        self.extra_discount.setText("0")
        self.extra_discount.textChanged.connect(self.update_totals)

        discount_row.addWidget(discount_text)
        discount_row.addWidget(self.extra_discount)

        summary_layout.addLayout(discount_row)
        summary_layout.addWidget(self.discount_label)

        total_box = QFrame()
        total_box.setStyleSheet("""
            QFrame {
                background: #ecfdf5;
                border: 1px solid #bbf7d0;
                border-radius: 12px;
            }
        """)
        total_layout = QVBoxLayout(total_box)

        total_text = QLabel("Grand Total")
        total_text.setStyleSheet("color: #047857; font-weight: bold;")

        self.net_label = QLabel("₹0.00")
        self.net_label.setStyleSheet("font-size: 30px; font-weight: bold; color: #047857;")

        total_layout.addWidget(total_text)
        total_layout.addWidget(self.net_label)

        summary_layout.addWidget(total_box)

        payment_title = QLabel("Payment Details")
        payment_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #0f2747;")
        summary_layout.addWidget(payment_title)

        self.payment_mode = QComboBox()
        self.payment_mode.addItems(["Cash", "UPI", "Card", "Credit / Udhaar", "Partial Payment"])
        self.payment_mode.currentTextChanged.connect(self.payment_mode_changed)
        summary_layout.addWidget(self.payment_mode)

        self.paid_amount = QLineEdit()
        self.paid_amount.setText("0")
        self.paid_amount.setPlaceholderText("Paid Amount")
        self.paid_amount.textChanged.connect(self.update_totals)
        summary_layout.addWidget(self.paid_amount)

        pending_box = QFrame()
        pending_box.setStyleSheet("""
            QFrame {
                background: #fff1f2;
                border: 1px solid #fecdd3;
                border-radius: 12px;
            }
        """)

        pending_layout = QVBoxLayout(pending_box)

        pending_text = QLabel("Pending / Credit Amount")
        pending_text.setStyleSheet("color: #be123c; font-weight: bold;")

        self.pending_label = QLabel("₹0.00")
        self.pending_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #be123c;")

        pending_layout.addWidget(pending_text)
        pending_layout.addWidget(self.pending_label)

        summary_layout.addWidget(pending_box)

        save_btn = QPushButton("Generate & Print Bill  (F6)")
        save_btn.setStyleSheet("background: #16a34a; color: white; font-size: 15px;")
        save_btn.clicked.connect(self.save_bill)

        share_btn = QPushButton("Share Last Bill WhatsApp")
        share_btn.setStyleSheet("background: #22c55e; color: white; font-size: 15px;")
        share_btn.clicked.connect(self.share_last_bill_whatsapp)

        clear_btn = QPushButton("Clear Invoice")
        clear_btn.setStyleSheet("background: #ffffff; color: #475569; border: 1px solid #cbd5e1;")
        clear_btn.clicked.connect(self.clear_bill)

        summary_layout.addWidget(save_btn)
        summary_layout.addWidget(share_btn)
        summary_layout.addWidget(clear_btn)
        summary_layout.addStretch()

        content.addWidget(summary_card, 1)
        self.setup_shortcuts()
        self.customer_name.setFocus()
        main.addLayout(content)

    def create_summary_label(self, title, value):
        label = QLabel(f"{title}: {value}")
        label.setStyleSheet("font-size: 14px; font-weight: bold; color: #334155;")
        return label

    def load_medicines(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                m.id, m.name, m.company, m.gst_percent,
                b.id, b.batch_no, b.expiry_date, b.mrp,
                b.selling_price, b.quantity
            FROM medicines m
            JOIN medicine_batches b ON m.id = b.medicine_id
            WHERE b.quantity > 0
            AND IFNULL(m.is_active, 1) = 1
            ORDER BY m.name
        """)

        rows = cur.fetchall()
        conn.close()

        self.medicine_map = {}
        names = []

        for row in rows:
            med_id, name, company, gst, batch_id, batch, expiry, mrp, rate, stock = row

            key = f"{name} | {company} | Batch: {batch} | Stock: {stock}"

            self.medicine_map[key] = {
                "medicine_id": med_id,
                "name": name,
                "company": company,
                "gst": float(gst or 0),
                "batch_id": batch_id,
                "batch": batch,
                "expiry": expiry,
                "mrp": float(mrp or 0),
                "rate": float(rate or 0),
                "stock": int(stock or 0)
            }

            names.append(key)

        completer = QCompleter(names)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.search.setCompleter(completer)

    def add_item(self):
        key = self.search.text().strip()

        if key not in self.medicine_map:
            QMessageBox.warning(self, "Invalid Medicine", "Please select a valid medicine from search suggestions.")
            return

        try:
            quantity = int(self.qty.text() or 1)
        except ValueError:
            QMessageBox.warning(self, "Invalid Quantity", "Please enter a valid quantity.")
            return

        if quantity <= 0:
            QMessageBox.warning(self, "Invalid Quantity", "Quantity must be greater than zero.")
            return

        medicine = self.medicine_map[key]

        if quantity > medicine["stock"]:
            QMessageBox.warning(
                self,
                "Stock Not Available",
                f"Only {medicine['stock']} units are available."
            )
            return

        rate = medicine["rate"]
        gst_percent = medicine["gst"]
        base_total = quantity * rate
        gst_amount = 0 if self.bill_type.currentText() == "Non-GST Bill" else base_total * gst_percent / 100
        line_total = base_total + gst_amount

        self.items.append({
            "medicine_id": medicine["medicine_id"],
            "batch_id": medicine["batch_id"],
            "name": medicine["name"],
            "batch": medicine["batch"],
            "expiry": medicine["expiry"],
            "mrp": medicine["mrp"],
            "qty": quantity,
            "rate": rate,
            "gst": gst_percent,
            "gst_amount": gst_amount,
            "line_total": line_total
        })

        self.search.clear()
        self.qty.clear()
        self.update_totals()

    def refresh_table(self):
        self.table.setRowCount(0)

        for index, item in enumerate(self.items):
            self.table.insertRow(index)

            values = [
                index + 1,
                item["name"],
                item["batch"],
                item["expiry"],
                f"{item['mrp']:.2f}",
            ]

            for column, value in enumerate(values):
                table_item = QTableWidgetItem(str(value))
                table_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(index, column, table_item)

            quantity_widget = QWidget()
            quantity_layout = QHBoxLayout(quantity_widget)
            quantity_layout.setContentsMargins(0, 0, 0, 0)

            minus_button = QPushButton("-")
            minus_button.setFixedWidth(30)
            minus_button.setStyleSheet("background: #e2e8f0; color: #0f172a;")
            minus_button.clicked.connect(lambda checked, row=index: self.decrease_qty(row))

            quantity_label = QLabel(str(item["qty"]))
            quantity_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            quantity_label.setStyleSheet("font-weight: bold;")

            plus_button = QPushButton("+")
            plus_button.setFixedWidth(30)
            plus_button.setStyleSheet("background: #e2e8f0; color: #0f172a;")
            plus_button.clicked.connect(lambda checked, row=index: self.increase_qty(row))

            quantity_layout.addWidget(minus_button)
            quantity_layout.addWidget(quantity_label)
            quantity_layout.addWidget(plus_button)

            self.table.setCellWidget(index, 5, quantity_widget)

            remaining_values = [
                f"{item['gst']}%",
                f"{item['line_total']:.2f}",
            ]

            for column_offset, value in enumerate(remaining_values, start=6):
                table_item = QTableWidgetItem(str(value))
                table_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(index, column_offset, table_item)

            remove_button = QPushButton("Remove")
            remove_button.setStyleSheet("background: #dc2626; color: white;")
            remove_button.clicked.connect(lambda checked, row=index: self.remove_item(row))
            self.table.setCellWidget(index, 8, remove_button)

        self.item_count.setText(f"{len(self.items)} items")

    def update_totals(self):
        subtotal = 0
        gst_amount = 0

        for item in self.items:
            base_total = item["qty"] * item["rate"]

            if self.bill_type.currentText() == "Non-GST Bill":
                item["gst_amount"] = 0
            else:
                item["gst_amount"] = base_total * item["gst"] / 100

            item["line_total"] = base_total + item["gst_amount"]

            subtotal += base_total
            gst_amount += item["gst_amount"]

        try:
            discount = float(self.extra_discount.text() or 0)
        except ValueError:
            discount = 0

        net_amount = subtotal + gst_amount - discount

        if net_amount < 0:
            net_amount = 0

        try:
            paid = float(self.paid_amount.text() or 0)
        except ValueError:
            paid = 0

        pending = net_amount - paid

        if pending < 0:
            pending = 0

        self.subtotal_label.setText(f"Subtotal: ₹{subtotal:.2f}")
        self.gst_label.setText(f"GST: ₹{gst_amount:.2f}")
        self.discount_label.setText(f"Discount: -₹{discount:.2f}")
        self.net_label.setText(f"₹{net_amount:.2f}")
        self.pending_label.setText(f"₹{pending:.2f}")

        self.refresh_table()

    def share_last_bill_whatsapp(self):
        if not hasattr(self, "last_invoice_no"):
            QMessageBox.warning(self, "No Bill", "Generate a bill first.")
            return

        message = (
            f"Dear {self.last_customer_name},\n\n"
            f"Invoice No: {self.last_invoice_no}\n"
            f"Total: Rs. {self.last_total:.2f}\n"
            f"Paid: Rs. {self.last_paid:.2f}\n"
            f"Pending: Rs. {self.last_pending:.2f}\n\n"
            f"Thank you for visiting."
        )

        try:
            open_whatsapp_message(self.last_customer_phone, message)
        except Exception as error:
            QMessageBox.warning(self, "WhatsApp Error", str(error))

    def payment_mode_changed(self):
        if self.payment_mode.currentText() == "Credit / Udhaar":
            self.paid_amount.setText("0")

        self.update_totals()

    def generate_invoice_no(self):
        return "INV" + datetime.now().strftime("%Y%m%d%H%M%S")

    def save_bill(self):
        if not self.items:
            QMessageBox.warning(self, "Empty Invoice", "Please add at least one medicine.")
            return

        if not self.customer_name.text().strip():
            QMessageBox.warning(self, "Customer Required", "Customer name is required.")
            return

        subtotal = sum(item["qty"] * item["rate"] for item in self.items)

        if self.bill_type.currentText() == "Non-GST Bill":
            gst_amount = 0
        else:
            gst_amount = sum(item["gst_amount"] for item in self.items)

        try:
            discount = float(self.extra_discount.text() or 0)
        except ValueError:
            discount = 0

        net_amount = subtotal + gst_amount - discount

        if net_amount < 0:
            net_amount = 0

        try:
            paid = float(self.paid_amount.text() or 0)
        except ValueError:
            paid = 0

        pending = net_amount - paid

        if pending < 0:
            pending = 0

        if pending == 0:
            payment_status = "Paid"
        elif paid == 0:
            payment_status = "Credit"
        else:
            payment_status = "Partial"

        invoice_no = self.generate_invoice_no()
        sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = get_connection()
        cur = conn.cursor()

        try:
            phone = self.customer_phone.text().strip()

            if phone:
                cur.execute("SELECT id FROM customers WHERE phone = ?", (phone,))
                customer = cur.fetchone()
            else:
                customer = None

            if customer:
                customer_id = customer[0]
            else:
                cur.execute("""
                    INSERT INTO customers (name, phone, address)
                    VALUES (?, ?, ?)
                """, (
                    self.customer_name.text().strip(),
                    phone,
                    ""
                ))

                customer_id = cur.lastrowid

            cur.execute("""
                INSERT INTO sales
                (
                    invoice_no, customer_id, sale_date, bill_type,
                    total_amount, discount, gst_amount, net_amount,
                    payment_mode, paid_amount, pending_amount,
                    payment_status, doctor_name
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                invoice_no,
                customer_id,
                sale_date,
                self.bill_type.currentText(),
                subtotal,
                discount,
                gst_amount,
                net_amount,
                self.payment_mode.currentText(),
                paid,
                pending,
                payment_status,
                self.doctor_name.text().strip()
            ))

            sale_id = cur.lastrowid

            for item in self.items:
                cur.execute("""
                    INSERT INTO sale_items
                    (
                        sale_id, medicine_id, batch_id, quantity,
                        rate, gst_percent, discount, total
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    sale_id,
                    item["medicine_id"],
                    item["batch_id"],
                    item["qty"],
                    item["rate"],
                    item["gst"],
                    0,
                    item["line_total"]
                ))

                cur.execute("""
                    UPDATE medicine_batches
                    SET quantity = quantity - ?
                    WHERE id = ?
                """, (
                    item["qty"],
                    item["batch_id"]
                ))

                cur.execute("""
                    INSERT INTO stock_transactions
                    (
                        medicine_id, batch_id,
                        transaction_type, quantity, remarks
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    item["medicine_id"],
                    item["batch_id"],
                    "SALE",
                    item["qty"],
                    f"Sold in invoice {invoice_no}"
                ))

            if paid > 0:
                cur.execute("""
                    INSERT INTO credit_payments
                    (
                        customer_id, sale_id, payment_date,
                        amount, payment_mode, remarks
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    customer_id,
                    sale_id,
                    sale_date,
                    paid,
                    self.payment_mode.currentText(),
                    f"Payment received against invoice {invoice_no}"
                ))

            conn.commit()

            pdf_path = generate_invoice(
                invoice_no=invoice_no,
                customer_name=self.customer_name.text().strip(),
                phone=self.customer_phone.text().strip(),
                items=self.items,
                subtotal=subtotal,
                gst=gst_amount,
                discount=discount,
                total=net_amount,
                paid=paid,
                pending=pending
            )

            self.last_invoice_no = invoice_no
            self.last_customer_name = self.customer_name.text().strip()
            self.last_customer_phone = self.customer_phone.text().strip()
            self.last_total = net_amount
            self.last_paid = paid
            self.last_pending = pending

            self.print_invoice_file(pdf_path)

            whatsapp_message = (
                f"Dear {self.customer_name.text().strip()},\n\n"
                f"Your bill has been generated.\n"
                f"Invoice No: {invoice_no}\n"
                f"Total Amount: Rs. {net_amount:.2f}\n"
                f"Paid Amount: Rs. {paid:.2f}\n"
                f"Pending Amount: Rs. {pending:.2f}\n\n"
                f"Thank you for visiting."
            )

            # share_reply = QMessageBox.question(
            #     self,
            #     "Share on WhatsApp",
            #     "Do you want to share this bill on WhatsApp?",
            #     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            # )

            # if share_reply == QMessageBox.StandardButton.Yes:
            #     try:
            #         open_whatsapp_message(
            #             self.customer_phone.text().strip(),
            #             whatsapp_message
            #         )
            #     except Exception as error:
            #         QMessageBox.warning(
            #             self,
            #             "WhatsApp Error",
            #             f"Unable to open WhatsApp:\n{error}"
            #         )
            self.print_invoice_file(pdf_path)
            QMessageBox.information(
                self,
                "Invoice Saved",
                f"Invoice saved successfully.\n\n"
                f"Invoice No: {invoice_no}\n"
                f"PDF: {pdf_path}\n"
                f"Print command sent.\n"
                f"Paid: ₹{paid:.2f}\n"
                f"Pending: ₹{pending:.2f}"
            )

            self.clear_bill()
            self.load_medicines()

        except Exception as error:
            conn.rollback()
            QMessageBox.critical(self, "Save Failed", f"Unable to save invoice:\n{error}")

        finally:
            conn.close()

    def clear_bill(self):
        self.items = []
        self.customer_name.clear()
        self.customer_phone.clear()
        self.doctor_name.clear()
        self.search.clear()
        self.qty.clear()
        self.extra_discount.setText("0")
        self.paid_amount.setText("0")
        self.table.setRowCount(0)
        self.item_count.setText("0 items")
        self.update_totals()

    def remove_item(self, row):
        if 0 <= row < len(self.items):
            self.items.pop(row)
            self.update_totals()

    def increase_qty(self, row):
        if 0 <= row < len(self.items):
            item = self.items[row]
            available_stock = self.get_batch_stock(item["batch_id"])

            if item["qty"] + 1 > available_stock:
                QMessageBox.warning(
                    self,
                    "Stock Limit",
                    f"Only {available_stock} units are available."
                )
                return

            item["qty"] += 1
            self.update_totals()

    def decrease_qty(self, row):
        if 0 <= row < len(self.items):
            if self.items[row]["qty"] > 1:
                self.items[row]["qty"] -= 1
                self.update_totals()

    def get_batch_stock(self, batch_id):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT quantity FROM medicine_batches WHERE id = ?", (batch_id,))
        result = cur.fetchone()

        conn.close()

        return int(result[0]) if result else 0