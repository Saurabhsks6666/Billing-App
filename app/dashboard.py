from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QGridLayout, QListWidget, QListWidgetItem,
    QStackedWidget
)
from PyQt6.QtCore import Qt

from database.db import get_connection

from app.billing import BillingWindow
from app.medicine import MedicineWindow
from app.purchase import PurchaseWindow
from app.supplier import SupplierWindow
from app.customer import CustomerWindow
from app.history import BillHistoryWindow
from app.reports import ReportsWindow
from app.credit import CreditWindow
from app.backup import BackupWindow
from app.settings import SettingsWindow


class DashboardWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("MediTrack - Medical Store Billing")
        self.setGeometry(80, 40, 1400, 780)

        self.setup_ui()
        self.load_dashboard_data()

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

            QPushButton {
                border: none;
                border-radius: 8px;
                padding: 11px;
                font-weight: bold;
                font-size: 14px;
                text-align: left;
            }

            QPushButton:hover {
                background: #eaf2ff;
                color: #0d6efd;
            }
        """)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("""
            QFrame {
                background: #ffffff;
                border-right: 1px solid #d9e2ef;
                border-radius: 0px;
            }
        """)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(14, 16, 14, 16)
        sidebar_layout.setSpacing(8)

        logo = QLabel("💊 MediTrack\nMedical Store Billing")
        logo.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #12325c;
            padding: 12px;
        """)
        sidebar_layout.addWidget(logo)

        self.stack = QStackedWidget()

        self.dashboard_page = self.create_dashboard_page()
        self.billing_page = BillingWindow()
        self.medicine_page = MedicineWindow()
        self.purchase_page = PurchaseWindow()
        self.supplier_page = SupplierWindow()
        self.customer_page = CustomerWindow()
        self.history_page = BillHistoryWindow()
        self.reports_page = ReportsWindow()
        self.credit_page = CreditWindow()
        self.backup_page = BackupWindow()
        self.settings_page = SettingsWindow()

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.billing_page)
        self.stack.addWidget(self.medicine_page)
        self.stack.addWidget(self.purchase_page)
        self.stack.addWidget(self.supplier_page)
        self.stack.addWidget(self.customer_page)
        self.stack.addWidget(self.history_page)
        self.stack.addWidget(self.reports_page)
        self.stack.addWidget(self.credit_page)
        self.stack.addWidget(self.backup_page)
        self.stack.addWidget(self.settings_page)

        menu_items = [
            ("📊 Dashboard", 0),
            ("🧾 New Bill", 1),
            ("💊 Medicines", 2),
            ("📦 Purchase Entry", 3),
            ("🚚 Suppliers", 4),
            ("👥 Customers", 5),
            ("📜 Bill History", 6),
            ("📈 Reports", 7),
            ("💰 Udhaar Report", 8),
            ("💾 Backup / Restore", 9),
            ("⚙ Settings", 10),
        ]

        for text, index in menu_items:
            button = QPushButton(text)
            button.setFixedHeight(44)
            button.setStyleSheet("""
                QPushButton {
                    background: #ffffff;
                    color: #334155;
                    text-align: left;
                }
                QPushButton:hover {
                    background: #eaf2ff;
                    color: #0d6efd;
                }
            """)
            button.clicked.connect(lambda checked, page=index: self.change_page(page))
            sidebar_layout.addWidget(button)

        sidebar_layout.addStretch()

        footer = QLabel("Status: Database Connected")
        footer.setStyleSheet("color: #16a34a; font-weight: bold; padding: 10px;")
        sidebar_layout.addWidget(footer)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack)

    def change_page(self, index):
        self.stack.setCurrentIndex(index)

        if index == 0:
            self.load_dashboard_data()
        elif index == 2:
            self.medicine_page.load_data()
        elif index == 4:
            self.supplier_page.load_suppliers()
        elif index == 5:
            self.customer_page.load_customers()
        elif index == 6:
            self.history_page.load_bills()
        elif index == 7:
            self.reports_page.load_report()
        elif index == 8:
            self.credit_page.load_data()

    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        header = QFrame()
        header.setFixedHeight(72)
        header.setStyleSheet("""
            QFrame {
                background: #12325c;
                border-radius: 14px;
            }
        """)

        header_layout = QHBoxLayout(header)

        title_box = QVBoxLayout()

        title = QLabel("Dashboard")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")

        subtitle = QLabel("Overview of sales, stock, expiry alerts and pending payments")
        subtitle.setStyleSheet("color: #dbeafe; font-size: 13px;")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        header_layout.addLayout(title_box)
        header_layout.addStretch()

        layout.addWidget(header)

        cards = QGridLayout()
        cards.setSpacing(14)

        self.total_medicines_card = self.create_card("Total Medicines", "0", "💊", "#2563eb")
        self.total_stock_card = self.create_card("Total Stock", "0", "📦", "#16a34a")
        self.low_stock_card = self.create_card("Low Stock Items", "0", "⚠️", "#f59e0b")
        self.expiry_card = self.create_card("Expiring Soon", "0", "⏳", "#dc2626")

        cards.addWidget(self.total_medicines_card, 0, 0)
        cards.addWidget(self.total_stock_card, 0, 1)
        cards.addWidget(self.low_stock_card, 0, 2)
        cards.addWidget(self.expiry_card, 0, 3)

        layout.addLayout(cards)

        middle = QHBoxLayout()
        middle.setSpacing(14)

        low_stock_box = self.create_alert_box("⚠️ Low Stock Alert")
        self.low_stock_list = QListWidget()
        low_stock_box.layout().addWidget(self.low_stock_list)

        expiry_box = self.create_alert_box("⏳ Expiry Alert")
        self.expiry_list = QListWidget()
        expiry_box.layout().addWidget(self.expiry_list)

        quick_box = QFrame()
        quick_layout = QVBoxLayout(quick_box)
        quick_layout.setContentsMargins(16, 16, 16, 16)

        quick_title = QLabel("Quick Actions")
        quick_title.setStyleSheet("font-size: 17px; font-weight: bold; color: #0f2747;")
        quick_layout.addWidget(quick_title)

        new_bill = QPushButton("🧾 New Bill")
        new_bill.setStyleSheet("background: #2563eb; color: white; text-align: center;")
        new_bill.clicked.connect(lambda: self.change_page(1))

        add_medicine = QPushButton("💊 Add Medicine")
        add_medicine.setStyleSheet("background: #16a34a; color: white; text-align: center;")
        add_medicine.clicked.connect(lambda: self.change_page(2))

        purchase = QPushButton("📦 Purchase Entry")
        purchase.setStyleSheet("background: #7c3aed; color: white; text-align: center;")
        purchase.clicked.connect(lambda: self.change_page(3))

        quick_layout.addWidget(new_bill)
        quick_layout.addWidget(add_medicine)
        quick_layout.addWidget(purchase)
        quick_layout.addStretch()

        middle.addWidget(low_stock_box, 2)
        middle.addWidget(expiry_box, 2)
        middle.addWidget(quick_box, 1)

        layout.addLayout(middle)

        return page

    def create_card(self, title, value, icon, color):
        card = QFrame()
        card.setFixedHeight(105)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(16, 16, 16, 16)

        icon_label = QLabel(icon)
        icon_label.setFixedSize(58, 58)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet(f"""
            background: {color};
            color: white;
            border-radius: 12px;
            font-size: 26px;
        """)

        text = QLabel(f"{title}\n{value}")
        text.setStyleSheet("font-size: 16px; font-weight: bold; color: #0f2747;")

        layout.addWidget(icon_label)
        layout.addWidget(text)
        layout.addStretch()

        card.value_label = text
        return card

    def create_alert_box(self, title):
        box = QFrame()
        layout = QVBoxLayout(box)
        layout.setContentsMargins(16, 16, 16, 16)

        label = QLabel(title)
        label.setStyleSheet("font-size: 17px; font-weight: bold; color: #0f2747;")
        layout.addWidget(label)

        return box

    def load_dashboard_data(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM medicines WHERE IFNULL(is_active, 1) = 1")
        total_medicines = cur.fetchone()[0]

        cur.execute("""
            SELECT IFNULL(SUM(b.quantity), 0)
            FROM medicine_batches b
            JOIN medicines m ON b.medicine_id = m.id
            WHERE IFNULL(m.is_active, 1) = 1
        """)
        total_stock = cur.fetchone()[0]

        cur.execute("""
            SELECT COUNT(*)
            FROM medicines m
            JOIN medicine_batches b ON m.id = b.medicine_id
            WHERE IFNULL(m.is_active, 1) = 1
            AND b.quantity <= m.min_stock
        """)
        low_count = cur.fetchone()[0]

        cur.execute("""
            SELECT COUNT(*)
            FROM medicines m
            JOIN medicine_batches b ON m.id = b.medicine_id
            WHERE IFNULL(m.is_active, 1) = 1
            AND date(b.expiry_date) BETWEEN date('now') AND date('now', '+30 days')
        """)
        expiry_count = cur.fetchone()[0]

        self.total_medicines_card.value_label.setText(f"Total Medicines\n{total_medicines}")
        self.total_stock_card.value_label.setText(f"Total Stock\n{total_stock}")
        self.low_stock_card.value_label.setText(f"Low Stock Items\n{low_count}")
        self.expiry_card.value_label.setText(f"Expiring Soon\n{expiry_count}")

        self.low_stock_list.clear()

        cur.execute("""
            SELECT m.name, b.quantity, m.min_stock
            FROM medicines m
            JOIN medicine_batches b ON m.id = b.medicine_id
            WHERE IFNULL(m.is_active, 1) = 1
            AND b.quantity <= m.min_stock
            LIMIT 10
        """)

        for name, quantity, min_stock in cur.fetchall():
            self.low_stock_list.addItem(
                QListWidgetItem(f"{name} | Stock: {quantity} | Min: {min_stock}")
            )

        self.expiry_list.clear()

        cur.execute("""
            SELECT m.name, b.expiry_date, b.batch_no
            FROM medicines m
            JOIN medicine_batches b ON m.id = b.medicine_id
            WHERE IFNULL(m.is_active, 1) = 1
            AND date(b.expiry_date) BETWEEN date('now') AND date('now', '+30 days')
            LIMIT 10
        """)

        for name, expiry_date, batch_no in cur.fetchall():
            self.expiry_list.addItem(
                QListWidgetItem(f"{name} | Expiry: {expiry_date} | Batch: {batch_no}")
            )

        conn.close()