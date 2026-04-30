import os
import subprocess

from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QMessageBox
)
from PyQt6.QtCore import Qt
from database.db import get_connection


class BillHistoryWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Bill History")
        self.setGeometry(180, 80, 1150, 650)

        self.setup_ui()
        self.load_bills()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("Bill History / Reprint")
        title.setStyleSheet("font-size:24px; font-weight:bold;")
        layout.addWidget(title)

        search_row = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search by invoice no, customer name or phone...")
        self.search.textChanged.connect(self.load_bills)

        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.load_bills)

        search_row.addWidget(self.search)
        search_row.addWidget(refresh)

        layout.addLayout(search_row)

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Invoice No", "Date", "Customer", "Phone",
            "Total", "Paid", "Pending", "Open PDF", "Reprint"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)

        layout.addWidget(self.table)

    def load_bills(self):
        conn = get_connection()
        cur = conn.cursor()

        keyword = self.search.text().strip()

        query = """
            SELECT 
                s.invoice_no,
                s.sale_date,
                IFNULL(c.name, ''),
                IFNULL(c.phone, ''),
                s.net_amount,
                s.paid_amount,
                s.pending_amount
            FROM sales s
            LEFT JOIN customers c ON s.customer_id = c.id
            WHERE 1=1
        """

        params = []

        if keyword:
            query += """
                AND (
                    s.invoice_no LIKE ?
                    OR c.name LIKE ?
                    OR c.phone LIKE ?
                )
            """
            params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])

        query += " ORDER BY s.id DESC"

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
                f"₹{row[4]:.2f}",
                f"₹{row[5]:.2f}",
                f"₹{row[6]:.2f}",
            ]

            for c, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(r, c, item)

            open_btn = QPushButton("Open PDF")
            open_btn.setStyleSheet("background:#0d6efd; color:white; border-radius:5px;")
            open_btn.clicked.connect(lambda checked, inv=row[0]: self.open_pdf(inv))
            self.table.setCellWidget(r, 7, open_btn)
            print_btn = QPushButton("Print")
            print_btn.setStyleSheet("background:#198754; color:white; border-radius:5px;")
            print_btn.clicked.connect(lambda checked, inv=row[0]: self.reprint_pdf(inv))
            self.table.setCellWidget(r, 8, print_btn)

    def open_pdf(self, invoice_no):
        pdf_path = f"bills/{invoice_no}.pdf"

        if not os.path.exists(pdf_path):
            QMessageBox.warning(self, "Not Found", "PDF file not found.")
            return

        try:
            subprocess.Popen(["xdg-open", pdf_path])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unable to open PDF:\n{e}")

    def reprint_pdf(self, invoice_no):
        pdf_path = f"bills/{invoice_no}.pdf"

        if not os.path.exists(pdf_path):
            QMessageBox.warning(self, "Not Found", "PDF file not found.")
            return

        try:
            os.startfile(pdf_path, "print")

            QMessageBox.information(
                self,
                "Print Success",
                f"Invoice {invoice_no} default printer ko bhej diya gaya."
            )

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Printing failed:\n{e}")