from datetime import datetime
import pandas as pd

from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox,
    QMessageBox, QFrame, QFileDialog
)
from PyQt6.QtCore import Qt

from database.db import get_connection


class ReportsWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Reports")
        self.setGeometry(160, 80, 1200, 680)

        self.report_rows = []
        self.setup_ui()
        self.load_report()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget { background:#f4f6f9; font-family:Arial; }
            QFrame {
                background:white;
                border:1px solid #dfe3ea;
                border-radius:10px;
            }
            QComboBox {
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

        title = QLabel("📈 Reports Dashboard")
        title.setStyleSheet("color:white; font-size:20px; font-weight:bold;")

        header_layout.addWidget(title)
        header_layout.addStretch()
        main.addWidget(header)

        filter_row = QHBoxLayout()

        self.report_type = QComboBox()
        self.report_type.addItems([
            "Today Sales",
            "This Month Sales",
            "All Sales",
            "Purchase Report",
            "Profit Estimate",
            "Udhaar Report"
        ])
        self.report_type.currentTextChanged.connect(self.load_report)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setStyleSheet("background:#0d6efd; color:white;")
        refresh_btn.clicked.connect(self.load_report)

        export_btn = QPushButton("Export Excel")
        export_btn.setStyleSheet("background:#198754; color:white;")
        export_btn.clicked.connect(self.export_excel)

        filter_row.addWidget(QLabel("Report Type:"))
        filter_row.addWidget(self.report_type)
        filter_row.addStretch()
        filter_row.addWidget(refresh_btn)
        filter_row.addWidget(export_btn)

        main.addLayout(filter_row)

        cards = QHBoxLayout()

        self.total_sales_card = self.create_card("Total Sales", "₹0.00")
        self.total_paid_card = self.create_card("Paid Amount", "₹0.00")
        self.total_pending_card = self.create_card("Udhaar/Pending", "₹0.00")
        self.total_gst_card = self.create_card("GST Amount", "₹0.00")

        cards.addWidget(self.total_sales_card)
        cards.addWidget(self.total_paid_card)
        cards.addWidget(self.total_pending_card)
        cards.addWidget(self.total_gst_card)

        main.addLayout(cards)

        table_card = QFrame()
        table_layout = QVBoxLayout(table_card)

        self.table_title = QLabel("Report Data")
        self.table_title.setStyleSheet("font-size:16px; font-weight:bold;")
        table_layout.addWidget(self.table_title)

        self.table = QTableWidget()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)

        table_layout.addWidget(self.table)
        main.addWidget(table_card)

    def create_card(self, title, value):
        card = QFrame()
        card.setFixedHeight(90)

        layout = QVBoxLayout(card)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color:#6c757d; font-weight:bold;")

        lbl_value = QLabel(value)
        lbl_value.setStyleSheet("font-size:22px; font-weight:bold; color:#12325c;")

        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)

        card.value_label = lbl_value
        return card

    def load_report(self):
        report = self.report_type.currentText()

        if report == "Today Sales":
            self.load_sales_report("today")
        elif report == "This Month Sales":
            self.load_sales_report("month")
        elif report == "All Sales":
            self.load_sales_report("all")
        elif report == "Purchase Report":
            self.load_purchase_report()
        elif report == "Profit Estimate":
            self.load_profit_report()
        elif report == "Udhaar Report":
            self.load_udhaar_report()

    def load_sales_report(self, mode):
        conn = get_connection()
        cur = conn.cursor()

        where = ""
        params = []

        if mode == "today":
            where = "WHERE date(s.sale_date) = date('now')"
        elif mode == "month":
            where = "WHERE strftime('%Y-%m', s.sale_date) = strftime('%Y-%m', 'now')"

        cur.execute(f"""
            SELECT 
                s.invoice_no,
                s.sale_date,
                IFNULL(c.name, ''),
                s.bill_type,
                s.net_amount,
                s.paid_amount,
                s.pending_amount,
                s.gst_amount,
                s.payment_status
            FROM sales s
            LEFT JOIN customers c ON s.customer_id = c.id
            {where}
            ORDER BY s.id DESC
        """, params)

        rows = cur.fetchall()

        cur.execute(f"""
            SELECT 
                IFNULL(SUM(s.net_amount),0),
                IFNULL(SUM(s.paid_amount),0),
                IFNULL(SUM(s.pending_amount),0),
                IFNULL(SUM(s.gst_amount),0)
            FROM sales s
            {where}
        """, params)

        summary = cur.fetchone()
        conn.close()

        self.set_cards(summary)
        headers = [
            "Invoice", "Date", "Customer", "Bill Type",
            "Total", "Paid", "Pending", "GST", "Status"
        ]
        self.fill_table(headers, rows)
        self.table_title.setText("Sales Report")

    def load_purchase_report(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                p.invoice_no,
                p.purchase_date,
                IFNULL(s.name, ''),
                p.total_amount,
                p.gst_amount,
                p.net_amount,
                p.payment_mode
            FROM purchases p
            LEFT JOIN suppliers s ON p.supplier_id = s.id
            ORDER BY p.id DESC
        """)

        rows = cur.fetchall()

        cur.execute("""
            SELECT 
                IFNULL(SUM(net_amount),0),
                IFNULL(SUM(net_amount),0),
                0,
                IFNULL(SUM(gst_amount),0)
            FROM purchases
        """)

        summary = cur.fetchone()
        conn.close()

        self.set_cards(summary, sales_title="Total Purchase", paid_title="Purchase Amount")
        headers = [
            "Invoice", "Date", "Supplier", "Base Amount",
            "GST", "Net Amount", "Payment Mode"
        ]
        self.fill_table(headers, rows)
        self.table_title.setText("Purchase Report")

    def load_profit_report(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                s.invoice_no,
                s.sale_date,
                m.name,
                si.quantity,
                si.rate AS selling_price,
                b.purchase_price,
                ROUND((si.rate - b.purchase_price) * si.quantity, 2) AS profit
            FROM sale_items si
            JOIN sales s ON si.sale_id = s.id
            JOIN medicines m ON si.medicine_id = m.id
            JOIN medicine_batches b ON si.batch_id = b.id
            ORDER BY s.id DESC
        """)

        rows = cur.fetchall()

        total_profit = sum(float(row[6] or 0) for row in rows)

        cur.execute("""
            SELECT 
                IFNULL(SUM(net_amount),0),
                IFNULL(SUM(paid_amount),0),
                IFNULL(SUM(pending_amount),0),
                IFNULL(SUM(gst_amount),0)
            FROM sales
        """)
        summary = cur.fetchone()
        conn.close()

        self.set_cards(summary)
        self.total_pending_card.value_label.setText(f"Profit Estimate\n₹{total_profit:.2f}")

        headers = [
            "Invoice", "Date", "Medicine", "Qty",
            "Selling Price", "Purchase Price", "Profit"
        ]
        self.fill_table(headers, rows)
        self.table_title.setText("Profit Estimate Report")

    def load_udhaar_report(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                c.name,
                c.phone,
                ROUND(SUM(s.pending_amount), 2),
                MAX(s.sale_date),
                COUNT(s.id)
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            WHERE s.pending_amount > 0
            GROUP BY c.id
            ORDER BY SUM(s.pending_amount) DESC
        """)

        rows = cur.fetchall()

        total_pending = sum(float(row[2] or 0) for row in rows)

        conn.close()

        self.total_sales_card.value_label.setText("Total Customers\n" + str(len(rows)))
        self.total_paid_card.value_label.setText("Paid Amount\n₹0.00")
        self.total_pending_card.value_label.setText(f"Total Udhaar\n₹{total_pending:.2f}")
        self.total_gst_card.value_label.setText("GST Amount\n₹0.00")

        headers = [
            "Customer", "Phone", "Pending Amount",
            "Last Bill Date", "Pending Bills"
        ]
        self.fill_table(headers, rows)
        self.table_title.setText("Udhaar Report")

    def set_cards(self, summary, sales_title="Total Sales", paid_title="Paid Amount"):
        total, paid, pending, gst = summary

        self.total_sales_card.value_label.setText(f"{sales_title}\n₹{total:.2f}")
        self.total_paid_card.value_label.setText(f"{paid_title}\n₹{paid:.2f}")
        self.total_pending_card.value_label.setText(f"Udhaar/Pending\n₹{pending:.2f}")
        self.total_gst_card.value_label.setText(f"GST Amount\n₹{gst:.2f}")

    def fill_table(self, headers, rows):
        self.report_rows = rows

        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(0)

        for r, row in enumerate(rows):
            self.table.insertRow(r)

            for c, value in enumerate(row):
                item = QTableWidgetItem(str(value or ""))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(r, c, item)

    def export_excel(self):
        if not self.report_rows:
            QMessageBox.warning(self, "No Data", "Export ke liye data available nahi hai.")
            return

        headers = [
            self.table.horizontalHeaderItem(i).text()
            for i in range(self.table.columnCount())
        ]

        data = []
        for row in self.report_rows:
            data.append(list(row))

        df = pd.DataFrame(data, columns=headers)

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Report",
            f"{self.report_type.currentText()}_{datetime.now().strftime('%Y%m%d')}.xlsx",
            "Excel Files (*.xlsx)"
        )

        if not file_path:
            return

        if not file_path.endswith(".xlsx"):
            file_path += ".xlsx"

        try:
            df.to_excel(file_path, index=False)
            QMessageBox.information(self, "Success", f"Report exported:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed:\n{e}")