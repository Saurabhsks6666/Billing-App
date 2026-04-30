from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QFrame
)
from PyQt6.QtCore import Qt
from database.db import get_connection


class CustomerWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Customer Management")
        self.setGeometry(180, 80, 1100, 650)

        self.selected_id = None
        self.setup_ui()
        self.load_customers()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget { background:#f4f6f9; font-family:Arial; }
            QFrame {
                background:white;
                border:1px solid #dfe3ea;
                border-radius:10px;
            }
            QLineEdit {
                padding:9px;
                border:1px solid #cfd6df;
                border-radius:6px;
                background:white;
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

        title = QLabel("👥 Customer Management")
        title.setStyleSheet("color:white; font-size:20px; font-weight:bold;")

        header_layout.addWidget(title)
        header_layout.addStretch()
        main.addWidget(header)

        form = QFrame()
        form_layout = QVBoxLayout(form)

        form_title = QLabel("Customer Details")
        form_title.setStyleSheet("font-size:16px; font-weight:bold;")
        form_layout.addWidget(form_title)

        row1 = QHBoxLayout()

        self.name = QLineEdit()
        self.name.setPlaceholderText("Customer name")

        self.phone = QLineEdit()
        self.phone.setPlaceholderText("Phone")

        row1.addWidget(self.name)
        row1.addWidget(self.phone)

        form_layout.addLayout(row1)

        self.address = QLineEdit()
        self.address.setPlaceholderText("Address")
        form_layout.addWidget(self.address)

        btn_row = QHBoxLayout()

        save_btn = QPushButton("💾 Save Customer")
        save_btn.setStyleSheet("background:#198754; color:white;")
        save_btn.clicked.connect(self.save_customer)

        update_btn = QPushButton("✏️ Update")
        update_btn.setStyleSheet("background:#0d6efd; color:white;")
        update_btn.clicked.connect(self.update_customer)

        delete_btn = QPushButton("🗑 Delete")
        delete_btn.setStyleSheet("background:#dc3545; color:white;")
        delete_btn.clicked.connect(self.delete_customer)

        clear_btn = QPushButton("Clear")
        clear_btn.setStyleSheet("background:white; color:#6c757d; border:1px solid #cfd6df;")
        clear_btn.clicked.connect(self.clear_form)

        btn_row.addWidget(save_btn)
        btn_row.addWidget(update_btn)
        btn_row.addWidget(delete_btn)
        btn_row.addWidget(clear_btn)

        form_layout.addLayout(btn_row)
        main.addWidget(form)

        search_row = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search customer by name or phone...")
        self.search.textChanged.connect(self.load_customers)

        search_row.addWidget(self.search)
        main.addLayout(search_row)

        table_card = QFrame()
        table_layout = QVBoxLayout(table_card)

        table_title = QLabel("Customer List")
        table_title.setStyleSheet("font-size:16px; font-weight:bold;")
        table_layout.addWidget(table_title)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Phone", "Address", "Total Udhaar"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.cellClicked.connect(self.select_customer)

        table_layout.addWidget(self.table)
        main.addWidget(table_card)

    def save_customer(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "Error", "Customer name required.")
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                INSERT INTO customers (name, phone, address)
                VALUES (?, ?, ?)
            """, (
                self.name.text().strip(),
                self.phone.text().strip(),
                self.address.text().strip()
            ))

            conn.commit()
            QMessageBox.information(self, "Success", "Customer saved successfully.")
            self.clear_form()
            self.load_customers()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Customer save failed:\n{e}")

        finally:
            conn.close()

    def load_customers(self):
        conn = get_connection()
        cur = conn.cursor()

        keyword = self.search.text().strip()

        query = """
            SELECT 
                c.id,
                c.name,
                c.phone,
                c.address,
                IFNULL(ROUND(SUM(s.pending_amount), 2), 0) AS total_udhaar
            FROM customers c
            LEFT JOIN sales s ON c.id = s.customer_id
            WHERE 1=1
        """

        params = []

        if keyword:
            query += """
                AND (
                    c.name LIKE ?
                    OR c.phone LIKE ?
                )
            """
            params.extend([f"%{keyword}%", f"%{keyword}%"])

        query += """
            GROUP BY c.id
            ORDER BY c.id DESC
        """

        cur.execute(query, params)
        rows = cur.fetchall()
        conn.close()

        self.table.setRowCount(0)

        for r, row in enumerate(rows):
            self.table.insertRow(r)

            values = [
                row[0],
                row[1],
                row[2],
                row[3],
                f"₹{row[4]:.2f}"
            ]

            for c, value in enumerate(values):
                item = QTableWidgetItem(str(value or ""))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if c == 4 and float(row[4] or 0) > 0:
                    item.setBackground(Qt.GlobalColor.yellow)

                self.table.setItem(r, c, item)

    def select_customer(self, row, column):
        self.selected_id = self.table.item(row, 0).text()
        self.name.setText(self.table.item(row, 1).text())
        self.phone.setText(self.table.item(row, 2).text())
        self.address.setText(self.table.item(row, 3).text())

    def update_customer(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Error", "Please select customer from table.")
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                UPDATE customers
                SET name=?, phone=?, address=?
                WHERE id=?
            """, (
                self.name.text().strip(),
                self.phone.text().strip(),
                self.address.text().strip(),
                self.selected_id
            ))

            conn.commit()
            QMessageBox.information(self, "Success", "Customer updated successfully.")
            self.clear_form()
            self.load_customers()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Customer update failed:\n{e}")

        finally:
            conn.close()

    def delete_customer(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Error", "Please select customer from table.")
            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            "Customer delete karna hai?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("DELETE FROM customers WHERE id=?", (self.selected_id,))
            conn.commit()

            QMessageBox.information(self, "Success", "Customer deleted successfully.")
            self.clear_form()
            self.load_customers()

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Customer delete failed:\n{e}\n\nAgar customer ke bills hain to delete nahi hoga."
            )

        finally:
            conn.close()

    def clear_form(self):
        self.selected_id = None
        self.name.clear()
        self.phone.clear()
        self.address.clear()