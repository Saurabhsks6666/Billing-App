from datetime import datetime, date

from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QDialog, QGridLayout, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QShortcut, QKeySequence
from PyQt6.QtWidgets import QDialogButtonBox

from database.db import get_connection


class MedicineDialog(QDialog):
    def __init__(self, parent=None, medicine_data=None):
        super().__init__(parent)

        self.medicine_data = medicine_data
        self.setWindowTitle("Medicine Details")
        self.setFixedSize(760, 560)

        self.setup_ui()

        if medicine_data:
            self.load_existing_data()

    def setup_ui(self):
        self.setStyleSheet("""
            QDialog {
                background: #f5f7fb;
                font-family: Arial;
            }

            QFrame {
                background: white;
                border: 1px solid #d9e2ef;
                border-radius: 12px;
            }

            QLabel {
                font-size: 13px;
                font-weight: bold;
                color: #334155;
            }

            QLineEdit, QComboBox {
                background: white;
                border: 1px solid #cfd8e3;
                border-radius: 8px;
                padding: 9px;
                font-size: 13px;
            }

            QPushButton {
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: bold;
                font-size: 13px;
            }
        """)

        main = QVBoxLayout(self)
        main.setContentsMargins(18, 18, 18, 18)

        title = QLabel("Medicine Details")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #0f2747;")
        main.addWidget(title)

        card = QFrame()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)

        self.name = QLineEdit()
        self.name.setPlaceholderText("Medicine name")

        self.salt = QLineEdit()
        self.salt.setPlaceholderText("Salt / composition")

        self.company = QLineEdit()
        self.company.setPlaceholderText("Company name")

        self.category = QComboBox()
        self.category.addItems([
            "Tablet", "Capsule", "Syrup", "Injection",
            "Cream", "Drops", "Powder", "Other"
        ])

        self.pack_size = QLineEdit()
        self.pack_size.setPlaceholderText("Pack size")

        self.batch_no = QLineEdit()
        self.batch_no.setPlaceholderText("Batch number")

        self.expiry_date = QLineEdit()
        self.expiry_date.setPlaceholderText("YYYY-MM-DD")

        self.hsn_code = QLineEdit()
        self.hsn_code.setPlaceholderText("HSN code")

        self.mrp = QLineEdit()
        self.mrp.setPlaceholderText("MRP")

        self.purchase_price = QLineEdit()
        self.purchase_price.setPlaceholderText("Purchase price")

        self.selling_price = QLineEdit()
        self.selling_price.setPlaceholderText("Selling price")

        self.gst_percent = QComboBox()
        self.gst_percent.addItems(["0", "5", "12", "18"])

        self.quantity = QLineEdit()
        self.quantity.setPlaceholderText("Current stock")

        self.min_stock = QLineEdit()
        self.min_stock.setPlaceholderText("Minimum stock")

        self.rack_location = QLineEdit()
        self.rack_location.setPlaceholderText("Rack location")

        fields = [
            ("Medicine Name *", self.name),
            ("Salt / Composition", self.salt),
            ("Company *", self.company),
            ("Category", self.category),
            ("Pack Size", self.pack_size),
            ("Batch No *", self.batch_no),
            ("Expiry Date *", self.expiry_date),
            ("HSN Code", self.hsn_code),
            ("MRP *", self.mrp),
            ("Purchase Price *", self.purchase_price),
            ("Selling Price *", self.selling_price),
            ("GST %", self.gst_percent),
            ("Current Stock *", self.quantity),
            ("Minimum Stock", self.min_stock),
            ("Rack Location", self.rack_location),
        ]

        row = 0
        column = 0

        for label_text, widget in fields:
            grid.addWidget(QLabel(label_text), row, column)
            grid.addWidget(widget, row + 1, column)

            column += 1
            if column > 2:
                column = 0
                row += 2

        layout.addLayout(grid)

        button_row = QHBoxLayout()

        cancel_button = QPushButton("Cancel")
        cancel_button.setStyleSheet("background: white; color: #475569; border: 1px solid #cbd5e1;")
        cancel_button.clicked.connect(self.reject)

        save_button = QPushButton("Save Medicine")
        save_button.setDefault(False)
        save_button.setAutoDefault(False)
        # save_button.setDefault(True)
        # save_button.setAutoDefault(True)
        save_button.setDefault(False)
        save_button.setAutoDefault(False)
        save_button.setStyleSheet("background: #16a34a; color: white;")
        save_button.clicked.connect(self.save_medicine)

        button_row.addStretch()
        button_row.addWidget(cancel_button)
        button_row.addWidget(save_button)

        layout.addLayout(button_row)
        main.addWidget(card)
        # self.name.returnPressed.connect(self.salt.setFocus)
        # self.salt.returnPressed.connect(self.company.setFocus)
        # self.company.returnPressed.connect(self.pack_size.setFocus)
        # self.pack_size.returnPressed.connect(self.batch_no.setFocus)
        # self.batch_no.returnPressed.connect(self.expiry_date.setFocus)
        # self.expiry_date.returnPressed.connect(self.hsn_code.setFocus)
        # self.hsn_code.returnPressed.connect(self.mrp.setFocus)
        # self.mrp.returnPressed.connect(self.purchase_price.setFocus)
        # self.purchase_price.returnPressed.connect(self.selling_price.setFocus)
        # self.selling_price.returnPressed.connect(self.quantity.setFocus)
        # self.quantity.returnPressed.connect(self.min_stock.setFocus)
        # self.min_stock.returnPressed.connect(self.rack_location.setFocus)
        # self.rack_location.returnPressed.connect(self.save_medicine)

        self.setTabOrder(self.name, self.salt)
        self.setTabOrder(self.salt, self.company)
        self.setTabOrder(self.company, self.category)
        self.setTabOrder(self.category, self.pack_size)
        self.setTabOrder(self.pack_size, self.batch_no)
        self.setTabOrder(self.batch_no, self.expiry_date)
        self.setTabOrder(self.expiry_date, self.hsn_code)
        self.setTabOrder(self.hsn_code, self.mrp)
        self.setTabOrder(self.mrp, self.purchase_price)
        self.setTabOrder(self.purchase_price, self.selling_price)
        self.setTabOrder(self.selling_price, self.gst_percent)
        self.setTabOrder(self.gst_percent, self.quantity)
        self.setTabOrder(self.quantity, self.min_stock)
        self.setTabOrder(self.min_stock, self.rack_location)

        save_button.setDefault(True)
        save_button.setAutoDefault(True)

    def load_existing_data(self):
        data = self.medicine_data

        self.name.setText(str(data.get("name", "")))
        self.salt.setText(str(data.get("salt_composition", "")))
        self.company.setText(str(data.get("company", "")))
        self.category.setCurrentText(str(data.get("category", "Other")))
        self.pack_size.setText(str(data.get("pack_size", "")))
        self.batch_no.setText(str(data.get("batch_no", "")))
        self.expiry_date.setText(str(data.get("expiry_date", "")))
        self.hsn_code.setText(str(data.get("hsn_code", "")))
        self.mrp.setText(str(data.get("mrp", "")))
        self.purchase_price.setText(str(data.get("purchase_price", "")))
        self.selling_price.setText(str(data.get("selling_price", "")))
        self.gst_percent.setCurrentText(str(int(float(data.get("gst_percent", 0)))))
        self.quantity.setText(str(data.get("quantity", "")))
        self.min_stock.setText(str(data.get("min_stock", "")))
        self.rack_location.setText(str(data.get("rack_location", "")))

    def validate_inputs(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "Validation Error", "Medicine name is required.")
            return False

        if not self.batch_no.text().strip():
            QMessageBox.warning(self, "Validation Error", "Batch number is required.")
            return False

        try:
            float(self.mrp.text() or 0)
            float(self.purchase_price.text() or 0)
            float(self.selling_price.text() or 0)
            int(self.quantity.text() or 0)
            int(self.min_stock.text() or 0)
        except ValueError:
            QMessageBox.warning(
                self,
                "Validation Error",
                "MRP, prices, stock and minimum stock must be valid numbers."
            )
            return False

        return True
    
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            current_widget = self.focusWidget()

            field_order = [
                self.name,
                self.salt,
                self.company,
                self.category,
                self.pack_size,
                self.batch_no,
                self.expiry_date,
                self.hsn_code,
                self.mrp,
                self.purchase_price,
                self.selling_price,
                self.gst_percent,
                self.quantity,
                self.min_stock,
                self.rack_location,
            ]

            if current_widget == self.rack_location:
                self.save_medicine()
                return

            if current_widget in field_order:
                index = field_order.index(current_widget)
                next_widget = field_order[index + 1]
                next_widget.setFocus()

                if hasattr(next_widget, "selectAll"):
                    next_widget.selectAll()

                return

        super().keyPressEvent(event)

    def save_medicine(self):
        if not self.validate_inputs():
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            medicine_values = (
                self.name.text().strip(),
                self.company.text().strip(),
                self.category.currentText(),
                self.hsn_code.text().strip(),
                float(self.gst_percent.currentText()),
                int(self.min_stock.text() or 0),
                self.salt.text().strip(),
                self.pack_size.text().strip(),
                self.rack_location.text().strip()
            )

            batch_values = (
                self.batch_no.text().strip(),
                self.expiry_date.text().strip(),
                float(self.mrp.text() or 0),
                float(self.purchase_price.text() or 0),
                float(self.selling_price.text() or 0),
                int(self.quantity.text() or 0)
            )

            if self.medicine_data:
                medicine_id = self.medicine_data["medicine_id"]
                batch_id = self.medicine_data["batch_id"]

                cur.execute("""
                    UPDATE medicines
                    SET name = ?,
                        company = ?,
                        category = ?,
                        hsn_code = ?,
                        gst_percent = ?,
                        min_stock = ?,
                        salt_composition = ?,
                        pack_size = ?,
                        rack_location = ?
                    WHERE id = ?
                """, medicine_values + (medicine_id,))

                cur.execute("""
                    UPDATE medicine_batches
                    SET batch_no = ?,
                        expiry_date = ?,
                        mrp = ?,
                        purchase_price = ?,
                        selling_price = ?,
                        quantity = ?
                    WHERE id = ?
                """, batch_values + (batch_id,))

            else:
                cur.execute("""
                    INSERT INTO medicines
                    (
                        name, company, category, hsn_code,
                        gst_percent, min_stock,
                        salt_composition, pack_size, rack_location
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, medicine_values)

                medicine_id = cur.lastrowid

                cur.execute("""
                    INSERT INTO medicine_batches
                    (
                        medicine_id, batch_no, expiry_date,
                        mrp, purchase_price, selling_price, quantity
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    medicine_id,
                    batch_values[0],
                    batch_values[1],
                    batch_values[2],
                    batch_values[3],
                    batch_values[4],
                    batch_values[5]
                ))

                batch_id = cur.lastrowid

                cur.execute("""
                    INSERT INTO stock_transactions
                    (
                        medicine_id, batch_id,
                        transaction_type, quantity, remarks
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    medicine_id,
                    batch_id,
                    "OPENING_STOCK",
                    batch_values[5],
                    "Opening stock created from medicine master"
                ))

            conn.commit()
            QMessageBox.information(self, "Success", "Medicine saved successfully.")
            self.accept()

        except Exception as error:
            conn.rollback()
            QMessageBox.critical(self, "Save Failed", f"Unable to save medicine:\n{error}")

        finally:
            conn.close()


class MedicineWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Medicine Master")
        self.setGeometry(90, 50, 1320, 740)

        self.rows = []

        self.setup_ui()
        self.setup_shortcuts()
        self.load_data()
       
    def restore_selected_medicine(self):
        medicine_id, batch_id = self.get_selected_ids()

        if not medicine_id:
            QMessageBox.warning(self, "No Selection", "Please select an inactive medicine.")
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                UPDATE medicines
                SET is_active = 1
                WHERE id = ?
            """, (medicine_id,))

            conn.commit()
            QMessageBox.information(self, "Restored", "Medicine restored successfully.")
            self.load_data()

        except Exception as error:
            conn.rollback()
            QMessageBox.critical(self, "Restore Failed", f"Unable to restore medicine:\n{error}")

        finally:
            conn.close()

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
                font-size: 13px;
            }

            QPushButton {
                border: none;
                border-radius: 8px;
                padding: 10px 14px;
                font-weight: bold;
                font-size: 13px;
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

        title = QLabel("Medicine Master")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")

        subtitle = QLabel("Manage medicines, batches, expiry dates and stock levels")
        subtitle.setStyleSheet("color: #dbeafe; font-size: 13px;")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        add_button = QPushButton("Add Medicine  (Ctrl+N)")
        add_button.setStyleSheet("background: #16a34a; color: white;")
        add_button.clicked.connect(self.add_medicine)

        refresh_button = QPushButton("Refresh  (F5)")
        refresh_button.setStyleSheet("background: #2563eb; color: white;")
        refresh_button.clicked.connect(self.load_data)

        header_layout.addLayout(title_box)
        header_layout.addStretch()
        header_layout.addWidget(refresh_button)
        header_layout.addWidget(add_button)

        main.addWidget(header)

        filter_card = QFrame()
        filter_layout = QHBoxLayout(filter_card)
        filter_layout.setContentsMargins(16, 14, 16, 14)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search by medicine, company, batch, salt or rack...")
        self.search.textChanged.connect(self.load_data)

        self.category_filter = QComboBox()
        self.category_filter.addItems([
            "All Categories", "Tablet", "Capsule", "Syrup", "Injection",
            "Cream", "Drops", "Powder", "Other"
        ])
        self.category_filter.currentTextChanged.connect(self.load_data)

        self.stock_filter = QComboBox()
        self.stock_filter.addItems([
            "All Active Stock",
            "Available",
            "Low Stock",
            "Out of Stock",
            "Inactive Medicines"
        ])
        self.stock_filter.currentTextChanged.connect(self.load_data)

        self.expiry_filter = QComboBox()
        self.expiry_filter.addItems(["All Expiry", "Expired", "Expiring in 30 Days", "Expiring in 90 Days"])
        self.expiry_filter.currentTextChanged.connect(self.load_data)

        filter_layout.addWidget(self.search, 3)
        filter_layout.addWidget(self.category_filter, 1)
        filter_layout.addWidget(self.stock_filter, 1)
        filter_layout.addWidget(self.expiry_filter, 1)

        main.addWidget(filter_card)

        table_card = QFrame()
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(16, 14, 16, 14)

        top_row = QHBoxLayout()

        table_title = QLabel("Medicine Inventory")
        table_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0f2747;")

        self.count_label = QLabel("0 records")
        self.count_label.setStyleSheet("color: #64748b; font-size: 13px;")

        edit_button = QPushButton("Edit Selected")
        edit_button.setStyleSheet("background: #f59e0b; color: white;")
        edit_button.clicked.connect(self.edit_selected_medicine)

        delete_button = QPushButton("Delete Selected")
        delete_button.setStyleSheet("background: #dc2626; color: white;")
        delete_button.clicked.connect(self.delete_selected_medicine)
        restore_button = QPushButton("Restore Selected")
        restore_button.setStyleSheet("background: #0d6efd; color: white;")
        restore_button.clicked.connect(self.restore_selected_medicine)
        top_row.addWidget(table_title)
        top_row.addStretch()
        top_row.addWidget(self.count_label)
        top_row.addWidget(edit_button)
        top_row.addWidget(delete_button)
        top_row.addWidget(restore_button)

        table_layout.addLayout(top_row)

        self.table = QTableWidget()
        self.table.setColumnCount(14)
        self.table.setHorizontalHeaderLabels([
            "Medicine ID", "Batch ID", "Medicine", "Company", "Category",
            "Batch", "Expiry", "MRP", "Selling Price", "Stock",
            "Min Stock", "GST", "Rack", "Status"
        ])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.doubleClicked.connect(self.edit_selected_medicine)

        self.table.setColumnHidden(0, True)
        self.table.setColumnHidden(1, True)

        table_layout.addWidget(self.table)
        main.addWidget(table_card)

    def setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+N"), self).activated.connect(self.add_medicine)
        QShortcut(QKeySequence("F5"), self).activated.connect(self.load_data)
        QShortcut(QKeySequence("Delete"), self).activated.connect(self.delete_selected_medicine)

    def load_data(self):
        conn = get_connection()
        cur = conn.cursor()

        query = """
            SELECT 
                m.id,
                b.id,
                m.name,
                m.company,
                m.category,
                m.hsn_code,
                m.gst_percent,
                m.min_stock,
                IFNULL(m.salt_composition, ''),
                IFNULL(m.pack_size, ''),
                IFNULL(m.rack_location, ''),
                b.batch_no,
                b.expiry_date,
                b.mrp,
                b.purchase_price,
                b.selling_price,
                b.quantity
            FROM medicines m
            JOIN medicine_batches b ON m.id = b.medicine_id
            WHERE 1 = 1
        """

        params = []

        keyword = self.search.text().strip()

        if keyword:
            query += """
                AND (
                    m.name LIKE ?
                    OR m.company LIKE ?
                    OR b.batch_no LIKE ?
                    OR m.salt_composition LIKE ?
                    OR m.rack_location LIKE ?
                )
            """
            params.extend([f"%{keyword}%"] * 5)

        if self.stock_filter.currentText() == "Inactive Medicines":
            query += " AND IFNULL(m.is_active, 1) = 0"
        else:
            query += " AND IFNULL(m.is_active, 1) = 1"

        if self.category_filter.currentText() != "All Categories":
            query += " AND m.category = ?"
            params.append(self.category_filter.currentText())

        if self.stock_filter.currentText() == "Available":
            query += " AND b.quantity > 0"

        elif self.stock_filter.currentText() == "Low Stock":
            query += " AND b.quantity <= m.min_stock AND b.quantity > 0"

        elif self.stock_filter.currentText() == "Out of Stock":
            query += " AND b.quantity <= 0"

        if self.expiry_filter.currentText() == "Expired":
            query += " AND date(b.expiry_date) < date('now')"

        elif self.expiry_filter.currentText() == "Expiring in 30 Days":
            query += " AND date(b.expiry_date) BETWEEN date('now') AND date('now', '+30 days')"

        elif self.expiry_filter.currentText() == "Expiring in 90 Days":
            query += " AND date(b.expiry_date) BETWEEN date('now') AND date('now', '+90 days')"

        query += " ORDER BY m.name ASC, b.expiry_date ASC"

        cur.execute(query, params)
        self.rows = cur.fetchall()

        conn.close()

        self.refresh_table()

    def refresh_table(self):
        self.table.setRowCount(0)

        for row_index, row in enumerate(self.rows):
            (
                medicine_id,
                batch_id,
                name,
                company,
                category,
                hsn_code,
                gst_percent,
                min_stock,
                salt_composition,
                pack_size,
                rack_location,
                batch_no,
                expiry_date,
                mrp,
                purchase_price,
                selling_price,
                quantity
            ) = row

            status = self.get_status(quantity, min_stock, expiry_date)

            values = [
                medicine_id,
                batch_id,
                name,
                company,
                category,
                batch_no,
                expiry_date,
                f"{mrp:.2f}",
                f"{selling_price:.2f}",
                quantity,
                min_stock,
                f"{gst_percent}%",
                rack_location,
                status
            ]

            self.table.insertRow(row_index)

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value or ""))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if status == "Expired":
                    item.setBackground(Qt.GlobalColor.red)
                    item.setForeground(Qt.GlobalColor.white)

                elif status == "Expiring Soon":
                    item.setBackground(Qt.GlobalColor.yellow)

                elif status == "Low Stock":
                    item.setBackground(Qt.GlobalColor.yellow)

                elif status == "Out of Stock":
                    item.setBackground(Qt.GlobalColor.lightGray)

                self.table.setItem(row_index, column, item)

        self.count_label.setText(f"{len(self.rows)} records")

    def get_status(self, quantity, min_stock, expiry_date):
        try:
            if expiry_date:
                expiry = datetime.strptime(str(expiry_date), "%Y-%m-%d").date()
                today = date.today()

                if expiry < today:
                    return "Expired"

                days_left = (expiry - today).days

                if days_left <= 30:
                    return "Expiring Soon"

        except ValueError:
            pass

        if int(quantity or 0) <= 0:
            return "Out of Stock"

        if int(quantity or 0) <= int(min_stock or 0):
            return "Low Stock"

        return "Available"

    def get_selected_ids(self):
        selected_row = self.table.currentRow()

        if selected_row < 0:
            return None, None

        medicine_id = int(self.table.item(selected_row, 0).text())
        batch_id = int(self.table.item(selected_row, 1).text())

        return medicine_id, batch_id

    def get_medicine_data(self, medicine_id, batch_id):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                m.id,
                b.id,
                m.name,
                m.company,
                m.category,
                m.hsn_code,
                m.gst_percent,
                m.min_stock,
                IFNULL(m.salt_composition, ''),
                IFNULL(m.pack_size, ''),
                IFNULL(m.rack_location, ''),
                b.batch_no,
                b.expiry_date,
                b.mrp,
                b.purchase_price,
                b.selling_price,
                b.quantity
            FROM medicines m
            JOIN medicine_batches b ON m.id = b.medicine_id
            WHERE m.id = ? AND b.id = ?
        """, (medicine_id, batch_id))

        row = cur.fetchone()
        conn.close()

        if not row:
            return None

        return {
            "medicine_id": row[0],
            "batch_id": row[1],
            "name": row[2],
            "company": row[3],
            "category": row[4],
            "hsn_code": row[5],
            "gst_percent": row[6],
            "min_stock": row[7],
            "salt_composition": row[8],
            "pack_size": row[9],
            "rack_location": row[10],
            "batch_no": row[11],
            "expiry_date": row[12],
            "mrp": row[13],
            "purchase_price": row[14],
            "selling_price": row[15],
            "quantity": row[16],
        }

    def add_medicine(self):
        dialog = MedicineDialog(self)

        if dialog.exec():
            self.load_data()

    def edit_selected_medicine(self):
        medicine_id, batch_id = self.get_selected_ids()

        if not medicine_id or not batch_id:
            QMessageBox.warning(self, "No Selection", "Please select a medicine record to edit.")
            return

        medicine_data = self.get_medicine_data(medicine_id, batch_id)

        if not medicine_data:
            QMessageBox.warning(self, "Not Found", "Selected medicine record was not found.")
            return

        dialog = MedicineDialog(self, medicine_data=medicine_data)

        if dialog.exec():
            self.load_data()

    def delete_selected_medicine(self):
        medicine_id, batch_id = self.get_selected_ids()

        if not medicine_id or not batch_id:
            QMessageBox.warning(self, "No Selection", "Please select a medicine record.")
            return

        reply = QMessageBox.question(
            self,
            "Confirm Deactivate",
            "Do you want to deactivate this medicine?\n\n"
            "It will not appear in billing search, but old sales and reports will remain safe.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                UPDATE medicines
                SET is_active = 0
                WHERE id = ?
            """, (medicine_id,))

            conn.commit()

            QMessageBox.information(
                self,
                "Deactivated",
                "Medicine deactivated successfully."
            )

            self.load_data()

        except Exception as error:
            conn.rollback()
            QMessageBox.critical(
                self,
                "Deactivate Failed",
                f"Unable to deactivate medicine:\n{error}"
            )

        finally:
            conn.close()