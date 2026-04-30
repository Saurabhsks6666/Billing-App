from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QFrame
)
from PyQt6.QtCore import Qt
from database.db import get_connection


class SupplierWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Supplier Management")
        self.setGeometry(180, 80, 1100, 650)

        self.selected_id = None
        self.setup_ui()
        self.load_suppliers()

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

        title = QLabel("🚚 Supplier Management")
        title.setStyleSheet("color:white; font-size:20px; font-weight:bold;")

        header_layout.addWidget(title)
        header_layout.addStretch()
        main.addWidget(header)

        form = QFrame()
        form_layout = QVBoxLayout(form)

        form_title = QLabel("Supplier Details")
        form_title.setStyleSheet("font-size:16px; font-weight:bold;")
        form_layout.addWidget(form_title)

        row1 = QHBoxLayout()

        self.name = QLineEdit()
        self.name.setPlaceholderText("Supplier name")

        self.phone = QLineEdit()
        self.phone.setPlaceholderText("Phone")

        self.gstin = QLineEdit()
        self.gstin.setPlaceholderText("GSTIN")

        row1.addWidget(self.name)
        row1.addWidget(self.phone)
        row1.addWidget(self.gstin)

        form_layout.addLayout(row1)

        self.address = QLineEdit()
        self.address.setPlaceholderText("Address")
        form_layout.addWidget(self.address)

        btn_row = QHBoxLayout()

        self.save_btn = QPushButton("💾 Save Supplier")
        self.save_btn.setStyleSheet("background:#198754; color:white;")
        self.save_btn.clicked.connect(self.save_supplier)

        update_btn = QPushButton("✏️ Update")
        update_btn.setStyleSheet("background:#0d6efd; color:white;")
        update_btn.clicked.connect(self.update_supplier)

        delete_btn = QPushButton("🗑 Delete")
        delete_btn.setStyleSheet("background:#dc3545; color:white;")
        delete_btn.clicked.connect(self.delete_supplier)

        clear_btn = QPushButton("Clear")
        clear_btn.setStyleSheet("background:white; color:#6c757d; border:1px solid #cfd6df;")
        clear_btn.clicked.connect(self.clear_form)

        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(update_btn)
        btn_row.addWidget(delete_btn)
        btn_row.addWidget(clear_btn)

        form_layout.addLayout(btn_row)

        main.addWidget(form)

        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search supplier by name, phone or GSTIN...")
        self.search.textChanged.connect(self.load_suppliers)

        search_row.addWidget(self.search)
        main.addLayout(search_row)

        table_card = QFrame()
        table_layout = QVBoxLayout(table_card)

        table_title = QLabel("Supplier List")
        table_title.setStyleSheet("font-size:16px; font-weight:bold;")
        table_layout.addWidget(table_title)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Phone", "GSTIN", "Address"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.cellClicked.connect(self.select_supplier)

        table_layout.addWidget(self.table)
        main.addWidget(table_card)

    def save_supplier(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "Error", "Supplier name required.")
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                INSERT INTO suppliers (name, phone, address, gstin)
                VALUES (?, ?, ?, ?)
            """, (
                self.name.text().strip(),
                self.phone.text().strip(),
                self.address.text().strip(),
                self.gstin.text().strip()
            ))

            conn.commit()
            QMessageBox.information(self, "Success", "Supplier saved successfully.")
            self.clear_form()
            self.load_suppliers()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Supplier save failed:\n{e}")

        finally:
            conn.close()

    def load_suppliers(self):
        conn = get_connection()
        cur = conn.cursor()

        keyword = self.search.text().strip()

        query = """
            SELECT id, name, phone, gstin, address
            FROM suppliers
            WHERE 1=1
        """
        params = []

        if keyword:
            query += """
                AND (
                    name LIKE ?
                    OR phone LIKE ?
                    OR gstin LIKE ?
                )
            """
            params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])

        query += " ORDER BY id DESC"

        cur.execute(query, params)
        rows = cur.fetchall()
        conn.close()

        self.table.setRowCount(0)

        for r, row in enumerate(rows):
            self.table.insertRow(r)

            for c, value in enumerate(row):
                item = QTableWidgetItem(str(value or ""))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(r, c, item)

    def select_supplier(self, row, column):
        self.selected_id = self.table.item(row, 0).text()
        self.name.setText(self.table.item(row, 1).text())
        self.phone.setText(self.table.item(row, 2).text())
        self.gstin.setText(self.table.item(row, 3).text())
        self.address.setText(self.table.item(row, 4).text())

    def update_supplier(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Error", "Please select supplier from table.")
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                UPDATE suppliers
                SET name=?, phone=?, address=?, gstin=?
                WHERE id=?
            """, (
                self.name.text().strip(),
                self.phone.text().strip(),
                self.address.text().strip(),
                self.gstin.text().strip(),
                self.selected_id
            ))

            conn.commit()
            QMessageBox.information(self, "Success", "Supplier updated successfully.")
            self.clear_form()
            self.load_suppliers()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Supplier update failed:\n{e}")

        finally:
            conn.close()

    def delete_supplier(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Error", "Please select supplier from table.")
            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            "Supplier delete karna hai?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("DELETE FROM suppliers WHERE id=?", (self.selected_id,))
            conn.commit()

            QMessageBox.information(self, "Success", "Supplier deleted successfully.")
            self.clear_form()
            self.load_suppliers()

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Supplier delete failed:\n{e}\n\nAgar supplier purchase me used hai to delete nahi hoga."
            )

        finally:
            conn.close()

    def clear_form(self):
        self.selected_id = None
        self.name.clear()
        self.phone.clear()
        self.gstin.clear()
        self.address.clear()