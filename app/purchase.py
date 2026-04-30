from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QFrame
)
from PyQt6.QtCore import Qt

from database.db import get_connection


class PurchaseWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Purchase Entry")
        self.setGeometry(140, 70, 1250, 720)

        self.items = []

        self.setup_ui()
        self.load_medicines()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background:#f4f6f9;
                font-family:Arial;
                color:#1f2d3d;
            }
            QFrame {
                background:white;
                border:1px solid #dfe3ea;
                border-radius:10px;
            }
            QLineEdit, QComboBox {
                background:white;
                padding:9px;
                border:1px solid #cfd6df;
                border-radius:6px;
            }
            QPushButton {
                border:none;
                border-radius:6px;
                padding:10px;
                font-weight:bold;
            }
        """)

        main = QVBoxLayout(self)

        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet("background:#12325c; border-radius:0px;")
        header_layout = QHBoxLayout(header)

        title = QLabel("📦 Purchase Entry")
        title.setStyleSheet("color:white; font-size:20px; font-weight:bold;")

        date = QLabel(datetime.now().strftime("%d %b %Y"))
        date.setStyleSheet("color:white;")

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(date)

        main.addWidget(header)

        body = QHBoxLayout()

        left = QVBoxLayout()

        supplier_card = QFrame()
        supplier_layout = QVBoxLayout(supplier_card)

        supplier_title = QLabel("Supplier / Invoice Details")
        supplier_title.setStyleSheet("font-size:16px; font-weight:bold;")
        supplier_layout.addWidget(supplier_title)

        row1 = QHBoxLayout()

        self.supplier_name = QLineEdit()
        self.supplier_name.setPlaceholderText("Supplier name")

        self.supplier_phone = QLineEdit()
        self.supplier_phone.setPlaceholderText("Supplier phone")

        self.invoice_no = QLineEdit()
        self.invoice_no.setPlaceholderText("Purchase invoice no")

        row1.addWidget(self.supplier_name)
        row1.addWidget(self.supplier_phone)
        row1.addWidget(self.invoice_no)

        supplier_layout.addLayout(row1)
        left.addWidget(supplier_card)

        item_card = QFrame()
        item_layout = QVBoxLayout(item_card)

        item_title = QLabel("Add Purchase Item")
        item_title.setStyleSheet("font-size:16px; font-weight:bold;")
        item_layout.addWidget(item_title)

        row2 = QHBoxLayout()

        self.medicine_combo = QComboBox()
        self.medicine_combo.setEditable(True)
        self.medicine_combo.setPlaceholderText("Select existing medicine")

        self.new_medicine = QLineEdit()
        self.new_medicine.setPlaceholderText("Or new medicine name")

        self.company = QLineEdit()
        self.company.setPlaceholderText("Company")

        row2.addWidget(self.medicine_combo)
        row2.addWidget(self.new_medicine)
        row2.addWidget(self.company)

        item_layout.addLayout(row2)

        row3 = QHBoxLayout()

        self.category = QComboBox()
        self.category.addItems(["Tablet", "Capsule", "Syrup", "Injection", "Cream", "Drops", "Other"])

        self.batch_no = QLineEdit()
        self.batch_no.setPlaceholderText("Batch no")

        self.expiry = QLineEdit()
        self.expiry.setPlaceholderText("Expiry YYYY-MM-DD")

        self.hsn = QLineEdit()
        self.hsn.setPlaceholderText("HSN")

        row3.addWidget(self.category)
        row3.addWidget(self.batch_no)
        row3.addWidget(self.expiry)
        row3.addWidget(self.hsn)

        item_layout.addLayout(row3)

        row4 = QHBoxLayout()

        self.qty = QLineEdit()
        self.qty.setPlaceholderText("Qty")

        self.purchase_price = QLineEdit()
        self.purchase_price.setPlaceholderText("Purchase price")

        self.mrp = QLineEdit()
        self.mrp.setPlaceholderText("MRP / Selling price")

        self.gst = QComboBox()
        self.gst.addItems(["0", "5", "12", "18"])

        self.min_stock = QLineEdit()
        self.min_stock.setPlaceholderText("Min stock")

        add_btn = QPushButton("➕ Add Item")
        add_btn.setStyleSheet("background:#0d6efd; color:white;")
        add_btn.clicked.connect(self.add_item)

        row4.addWidget(self.qty)
        row4.addWidget(self.purchase_price)
        row4.addWidget(self.mrp)
        row4.addWidget(self.gst)
        row4.addWidget(self.min_stock)
        row4.addWidget(add_btn)

        item_layout.addLayout(row4)

        left.addWidget(item_card)

        table_card = QFrame()
        table_layout = QVBoxLayout(table_card)

        table_title = QLabel("Purchase Items")
        table_title.setStyleSheet("font-size:16px; font-weight:bold;")
        table_layout.addWidget(table_title)

        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "#", "Medicine", "Company", "Batch", "Expiry",
            "Qty", "P.Price", "MRP", "GST%", "Remove"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)

        table_layout.addWidget(self.table)

        left.addWidget(table_card)

        body.addLayout(left, 3)

        summary = QFrame()
        summary.setFixedWidth(330)
        summary_layout = QVBoxLayout(summary)

        summary_title = QLabel("PURCHASE SUMMARY")
        summary_title.setStyleSheet("font-size:17px; font-weight:bold;")
        summary_layout.addWidget(summary_title)

        self.subtotal_label = QLabel("Subtotal                         ₹0.00")
        self.gst_label = QLabel("GST                              ₹0.00")
        self.net_label = QLabel("NET AMOUNT                       ₹0.00")
        self.net_label.setStyleSheet("font-size:18px; font-weight:bold; color:#087f5b;")

        summary_layout.addWidget(self.subtotal_label)
        summary_layout.addWidget(self.gst_label)
        summary_layout.addWidget(QLabel("────────────────────────"))
        summary_layout.addWidget(self.net_label)

        summary_layout.addWidget(QLabel("Payment Mode"))
        self.payment_mode = QComboBox()
        self.payment_mode.addItems(["Cash", "UPI", "Bank Transfer", "Credit"])
        summary_layout.addWidget(self.payment_mode)

        save_btn = QPushButton("💾 Save Purchase")
        save_btn.setStyleSheet("background:#198754; color:white; font-size:15px;")
        save_btn.clicked.connect(self.save_purchase)

        clear_btn = QPushButton("🗑 Clear")
        clear_btn.setStyleSheet("background:white; color:#6c757d; border:1px solid #cfd6df;")
        clear_btn.clicked.connect(self.clear_form)

        summary_layout.addWidget(save_btn)
        summary_layout.addWidget(clear_btn)
        summary_layout.addStretch()

        body.addWidget(summary, 1)

        main.addLayout(body)

    def load_medicines(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, name, company, category, hsn_code, gst_percent, min_stock
            FROM medicines
            ORDER BY name
        """)
        rows = cur.fetchall()
        conn.close()

        self.medicine_combo.clear()
        self.medicine_combo.addItem("Select existing medicine", None)

        self.medicine_data = {}

        for row in rows:
            med_id, name, company, category, hsn, gst, min_stock = row
            display = f"{name} | {company}"
            self.medicine_combo.addItem(display, med_id)
            self.medicine_data[med_id] = {
                "name": name,
                "company": company,
                "category": category,
                "hsn": hsn,
                "gst": gst,
                "min_stock": min_stock
            }

    def add_item(self):
        med_id = self.medicine_combo.currentData()

        if med_id:
            med = self.medicine_data.get(med_id)
            name = med["name"]
            company = med["company"]
            category = med["category"] or self.category.currentText()
            hsn = med["hsn"] or self.hsn.text()
            gst = float(med["gst"] or self.gst.currentText())
            min_stock = int(med["min_stock"] or self.min_stock.text() or 0)
        else:
            name = self.new_medicine.text().strip()
            company = self.company.text().strip()
            category = self.category.currentText()
            hsn = self.hsn.text().strip()
            gst = float(self.gst.currentText())
            min_stock = int(self.min_stock.text() or 0)

        if not name:
            QMessageBox.warning(self, "Error", "Medicine select karo ya new medicine name enter karo.")
            return

        if not self.batch_no.text():
            QMessageBox.warning(self, "Error", "Batch number required.")
            return

        try:
            qty = int(self.qty.text() or 0)
            purchase_price = float(self.purchase_price.text() or 0)
            mrp = float(self.mrp.text() or 0)
        except:
            QMessageBox.warning(self, "Error", "Qty, purchase price, MRP valid number hone chahiye.")
            return

        if qty <= 0:
            QMessageBox.warning(self, "Error", "Qty greater than 0 honi chahiye.")
            return

        base_total = qty * purchase_price
        gst_amount = base_total * gst / 100
        line_total = base_total + gst_amount

        self.items.append({
            "medicine_id": med_id,
            "name": name,
            "company": company,
            "category": category,
            "hsn": hsn,
            "gst": gst,
            "min_stock": min_stock,
            "batch_no": self.batch_no.text(),
            "expiry": self.expiry.text(),
            "qty": qty,
            "purchase_price": purchase_price,
            "mrp": mrp,
            "gst_amount": gst_amount,
            "line_total": line_total
        })

        self.clear_item_fields()
        self.refresh_table()
        self.update_totals()

    def refresh_table(self):
        self.table.setRowCount(0)

        for i, item in enumerate(self.items):
            self.table.insertRow(i)

            values = [
                i + 1,
                item["name"],
                item["company"],
                item["batch_no"],
                item["expiry"],
                item["qty"],
                f"{item['purchase_price']:.2f}",
                f"{item['mrp']:.2f}",
                item["gst"],
            ]

            for c, value in enumerate(values):
                cell = QTableWidgetItem(str(value))
                cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, c, cell)

            remove_btn = QPushButton("Remove")
            remove_btn.setStyleSheet("background:#dc3545; color:white; border-radius:5px;")
            remove_btn.clicked.connect(lambda checked, row=i: self.remove_item(row))
            self.table.setCellWidget(i, 9, remove_btn)

    def update_totals(self):
        subtotal = sum(item["qty"] * item["purchase_price"] for item in self.items)
        gst_amount = sum(item["gst_amount"] for item in self.items)
        net = subtotal + gst_amount

        self.subtotal_label.setText(f"Subtotal                         ₹{subtotal:.2f}")
        self.gst_label.setText(f"GST                              ₹{gst_amount:.2f}")
        self.net_label.setText(f"NET AMOUNT                       ₹{net:.2f}")

    def remove_item(self, row):
        if 0 <= row < len(self.items):
            self.items.pop(row)
            self.refresh_table()
            self.update_totals()

    def save_purchase(self):
        if not self.items:
            QMessageBox.warning(self, "Error", "No purchase items added.")
            return

        if not self.supplier_name.text():
            QMessageBox.warning(self, "Error", "Supplier name required.")
            return

        subtotal = sum(item["qty"] * item["purchase_price"] for item in self.items)
        gst_amount = sum(item["gst_amount"] for item in self.items)
        net = subtotal + gst_amount

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("SELECT id FROM suppliers WHERE name=? AND phone=?", (
                self.supplier_name.text(),
                self.supplier_phone.text()
            ))
            supplier = cur.fetchone()

            if supplier:
                supplier_id = supplier[0]
            else:
                cur.execute("""
                    INSERT INTO suppliers (name, phone, address, gstin)
                    VALUES (?, ?, ?, ?)
                """, (
                    self.supplier_name.text(),
                    self.supplier_phone.text(),
                    "",
                    ""
                ))
                supplier_id = cur.lastrowid

            purchase_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cur.execute("""
                INSERT INTO purchases
                (supplier_id, invoice_no, purchase_date, total_amount,
                 gst_amount, net_amount, payment_mode)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                supplier_id,
                self.invoice_no.text(),
                purchase_date,
                subtotal,
                gst_amount,
                net,
                self.payment_mode.currentText()
            ))

            purchase_id = cur.lastrowid

            for item in self.items:
                medicine_id = item["medicine_id"]

                if not medicine_id:
                    cur.execute("""
                        INSERT INTO medicines
                        (name, company, category, hsn_code, gst_percent, min_stock)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        item["name"],
                        item["company"],
                        item["category"],
                        item["hsn"],
                        item["gst"],
                        item["min_stock"]
                    ))
                    medicine_id = cur.lastrowid

                cur.execute("""
                    SELECT id, quantity
                    FROM medicine_batches
                    WHERE medicine_id=? AND batch_no=?
                """, (
                    medicine_id,
                    item["batch_no"]
                ))

                batch = cur.fetchone()

                if batch:
                    batch_id = batch[0]
                    cur.execute("""
                        UPDATE medicine_batches
                        SET quantity = quantity + ?,
                            expiry_date = ?,
                            mrp = ?,
                            purchase_price = ?,
                            selling_price = ?
                        WHERE id = ?
                    """, (
                        item["qty"],
                        item["expiry"],
                        item["mrp"],
                        item["purchase_price"],
                        item["mrp"],
                        batch_id
                    ))
                else:
                    cur.execute("""
                        INSERT INTO medicine_batches
                        (medicine_id, batch_no, expiry_date, mrp,
                         purchase_price, selling_price, quantity)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        medicine_id,
                        item["batch_no"],
                        item["expiry"],
                        item["mrp"],
                        item["purchase_price"],
                        item["mrp"],
                        item["qty"]
                    ))
                    batch_id = cur.lastrowid

                cur.execute("""
                    INSERT INTO purchase_items
                    (purchase_id, medicine_id, batch_id, quantity,
                     purchase_price, gst_percent, total)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    purchase_id,
                    medicine_id,
                    batch_id,
                    item["qty"],
                    item["purchase_price"],
                    item["gst"],
                    item["line_total"]
                ))

                cur.execute("""
                    INSERT INTO stock_transactions
                    (medicine_id, batch_id, transaction_type, quantity, remarks)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    medicine_id,
                    batch_id,
                    "PURCHASE",
                    item["qty"],
                    f"Purchase invoice {self.invoice_no.text()}"
                ))

            conn.commit()

            QMessageBox.information(
                self,
                "Success",
                f"Purchase saved successfully.\nStock updated.\nNet Amount: ₹{net:.2f}"
            )

            self.clear_form()
            self.load_medicines()

        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Error", f"Purchase save failed:\n{e}")

        finally:
            conn.close()

    def clear_item_fields(self):
        self.medicine_combo.setCurrentIndex(0)
        self.new_medicine.clear()
        self.company.clear()
        self.batch_no.clear()
        self.expiry.clear()
        self.hsn.clear()
        self.qty.clear()
        self.purchase_price.clear()
        self.mrp.clear()
        self.min_stock.clear()

    def clear_form(self):
        self.items = []
        self.supplier_name.clear()
        self.supplier_phone.clear()
        self.invoice_no.clear()
        self.clear_item_fields()
        self.table.setRowCount(0)
        self.update_totals()