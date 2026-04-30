from datetime import datetime
from app.whatsapp import open_whatsapp_message

from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QMessageBox, QDialog, QLineEdit,
    QComboBox, QHBoxLayout
)
from PyQt6.QtCore import Qt
from database.db import get_connection


class ReceivePaymentDialog(QDialog):
    def __init__(self, customer_id, customer_name, total_pending, parent=None):
        super().__init__(parent)
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.total_pending = float(total_pending)

        self.setWindowTitle("Receive Payment")
        self.setFixedSize(420, 280)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel(f"Receive Payment - {self.customer_name}")
        title.setStyleSheet("font-size:20px; font-weight:bold;")
        layout.addWidget(title)

        self.pending_label = QLabel(f"Total Pending: ₹{self.total_pending:.2f}")
        self.pending_label.setStyleSheet("font-size:16px; color:#dc3545; font-weight:bold;")
        layout.addWidget(self.pending_label)

        self.amount = QLineEdit()
        self.amount.setPlaceholderText("Enter received amount")
        layout.addWidget(self.amount)

        self.mode = QComboBox()
        self.mode.addItems(["Cash", "UPI", "Card"])
        layout.addWidget(self.mode)

        self.remarks = QLineEdit()
        self.remarks.setPlaceholderText("Remarks optional")
        layout.addWidget(self.remarks)

        btn_row = QHBoxLayout()

        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)

        save = QPushButton("Receive Payment")
        save.setStyleSheet("background:#198754; color:white; font-weight:bold;")
        save.clicked.connect(self.receive_payment)

        btn_row.addWidget(cancel)
        btn_row.addWidget(save)

        layout.addLayout(btn_row)

    def receive_payment(self):
        try:
            amount = float(self.amount.text() or 0)
        except:
            QMessageBox.warning(self, "Error", "Enter valid amount.")
            return

        if amount <= 0:
            QMessageBox.warning(self, "Error", "Amount must be greater than 0.")
            return

        if amount > self.total_pending:
            QMessageBox.warning(self, "Error", "Amount pending se zyada nahi ho sakta.")
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            remaining_amount = amount
            payment_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cur.execute("""
                SELECT id, pending_amount
                FROM sales
                WHERE customer_id=? AND pending_amount > 0
                ORDER BY sale_date ASC
            """, (self.customer_id,))

            bills = cur.fetchall()

            for sale_id, pending in bills:
                if remaining_amount <= 0:
                    break

                pending = float(pending)

                if remaining_amount >= pending:
                    pay_now = pending
                    new_pending = 0
                    status = "Paid"
                else:
                    pay_now = remaining_amount
                    new_pending = pending - remaining_amount
                    status = "Partial"

                cur.execute("""
                    UPDATE sales
                    SET paid_amount = paid_amount + ?,
                        pending_amount = ?,
                        payment_status = ?
                    WHERE id = ?
                """, (
                    pay_now,
                    new_pending,
                    status,
                    sale_id
                ))

                cur.execute("""
                    INSERT INTO credit_payments
                    (customer_id, sale_id, payment_date, amount, payment_mode, remarks)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    self.customer_id,
                    sale_id,
                    payment_date,
                    pay_now,
                    self.mode.currentText(),
                    self.remarks.text()
                ))

                remaining_amount -= pay_now

            conn.commit()
            QMessageBox.information(self, "Success", "Payment received successfully.")
            self.accept()

        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Error", f"Payment failed:\n{e}")

        finally:
            conn.close()


class CreditWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Customer Udhaar Report")
        self.setGeometry(220, 100, 1100, 620)

        self.customer_rows = []
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("Customer Udhaar / Pending Payment Report")
        title.setStyleSheet("font-size:24px; font-weight:bold;")
        layout.addWidget(title)

        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.load_data)
        layout.addWidget(refresh)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Customer ID", "Customer Name", "Phone", "Total Pending",
            "Last Bill Date", "Receive Payment", "WhatsApp Reminder"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.cellClicked.connect(self.handle_click)

        layout.addWidget(self.table)

    def load_data(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                c.id,
                c.name,
                c.phone,
                ROUND(SUM(s.pending_amount), 2) AS total_pending,
                MAX(s.sale_date) AS last_bill_date
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            WHERE s.pending_amount > 0
            GROUP BY c.id
            ORDER BY total_pending DESC
        """)

        rows = cur.fetchall()
        conn.close()

        self.customer_rows = rows
        self.table.setRowCount(0)

        for r, row in enumerate(rows):
            self.table.insertRow(r)

            values = [
                row[0],
                row[1],
                row[2],
                f"₹{row[3]}",
                row[4],
                "Receive Payment",
                "Send Reminder"
            ]

            for c, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if c == 5:
                    item.setBackground(Qt.GlobalColor.green)
                    item.setForeground(Qt.GlobalColor.white)

                if c == 6:
                    item.setBackground(Qt.GlobalColor.blue)
                    item.setForeground(Qt.GlobalColor.white)

                self.table.setItem(r, c, item)

    def handle_click(self, row, column):
        customer_id = self.table.item(row, 0).text()
        customer_name = self.table.item(row, 1).text()
        phone = self.table.item(row, 2).text()
        pending_text = self.table.item(row, 3).text().replace("₹", "").strip()

        if column == 5:
            dialog = ReceivePaymentDialog(
                customer_id=customer_id,
                customer_name=customer_name,
                total_pending=pending_text,
                parent=self
            )

            if dialog.exec():
                self.load_data()

        elif column == 6:
            message = (
                f"Dear {customer_name},\n\n"
                f"This is a payment reminder from our medical store.\n"
                f"Your pending amount is Rs. {pending_text}.\n\n"
                f"Please clear the pending amount at your convenience.\n"
                f"Thank you."
            )

            try:
                open_whatsapp_message(phone, message)
            except Exception as error:
                QMessageBox.warning(
                    self,
                    "WhatsApp Error",
                    f"Unable to open WhatsApp:\n{error}"
                )