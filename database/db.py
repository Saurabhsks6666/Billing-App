import sys
import sqlite3
from pathlib import Path

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "medical_store.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'cashier',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS shop_profile (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        shop_name TEXT NOT NULL,
        owner_name TEXT,
        address TEXT,
        phone TEXT,
        gstin TEXT,
        drug_license TEXT,
        footer_note TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        address TEXT,
        gstin TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        address TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        company TEXT,
        category TEXT,
        hsn_code TEXT,
        gst_percent REAL DEFAULT 0,
        min_stock INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicine_batches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        medicine_id INTEGER NOT NULL,
        batch_no TEXT NOT NULL,
        expiry_date TEXT,
        mrp REAL NOT NULL,
        purchase_price REAL NOT NULL,
        selling_price REAL NOT NULL,
        quantity INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY (medicine_id) REFERENCES medicines(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER,
        invoice_no TEXT,
        purchase_date TEXT,
        total_amount REAL DEFAULT 0,
        gst_amount REAL DEFAULT 0,
        net_amount REAL DEFAULT 0,
        payment_mode TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS purchase_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        purchase_id INTEGER NOT NULL,
        medicine_id INTEGER NOT NULL,
        batch_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        purchase_price REAL NOT NULL,
        gst_percent REAL DEFAULT 0,
        total REAL NOT NULL,
        FOREIGN KEY (purchase_id) REFERENCES purchases(id),
        FOREIGN KEY (medicine_id) REFERENCES medicines(id),
        FOREIGN KEY (batch_id) REFERENCES medicine_batches(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_no TEXT UNIQUE NOT NULL,
        customer_id INTEGER,
        sale_date TEXT,
        bill_type TEXT NOT NULL,
        total_amount REAL DEFAULT 0,
        discount REAL DEFAULT 0,
        gst_amount REAL DEFAULT 0,
        net_amount REAL DEFAULT 0,
        payment_mode TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (customer_id) REFERENCES customers(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sale_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER NOT NULL,
        medicine_id INTEGER NOT NULL,
        batch_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        rate REAL NOT NULL,
        gst_percent REAL DEFAULT 0,
        discount REAL DEFAULT 0,
        total REAL NOT NULL,
        FOREIGN KEY (sale_id) REFERENCES sales(id),
        FOREIGN KEY (medicine_id) REFERENCES medicines(id),
        FOREIGN KEY (batch_id) REFERENCES medicine_batches(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stock_transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        medicine_id INTEGER NOT NULL,
        batch_id INTEGER NOT NULL,
        transaction_type TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        remarks TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (medicine_id) REFERENCES medicines(id),
        FOREIGN KEY (batch_id) REFERENCES medicine_batches(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales_returns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER NOT NULL,
        return_date TEXT,
        reason TEXT,
        amount REAL DEFAULT 0,
        FOREIGN KEY (sale_id) REFERENCES sales(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS purchase_returns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        purchase_id INTEGER NOT NULL,
        return_date TEXT,
        reason TEXT,
        amount REAL DEFAULT 0,
        FOREIGN KEY (purchase_id) REFERENCES purchases(id)
    )
    """)

    cursor.execute("""
    INSERT OR IGNORE INTO users (id, username, password, role)
    VALUES (1, 'admin', 'admin123', 'admin')
    """)

    cursor.execute("""
    INSERT OR IGNORE INTO shop_profile 
    (id, shop_name, owner_name, address, phone, gstin, drug_license, footer_note)
    VALUES 
    (1, 'Your Medical Store', 'Owner Name', 'Shop Address', 'Phone Number', '', '', 'Thank you for visiting')
    """)

    conn.commit()
    conn.close()
def upgrade_database():
    conn = get_connection()
    cursor = conn.cursor()

    extra_columns = {
        "medicines": [
            ("salt_composition", "TEXT"),
            ("pack_size", "TEXT"),
            ("rack_location", "TEXT")
        ]
    }

    for table, columns in extra_columns.items():
        cursor.execute(f"PRAGMA table_info({table})")
        existing = [col[1] for col in cursor.fetchall()]

        for col_name, col_type in columns:
            if col_name not in existing:
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}")

    conn.commit()
    conn.close()
def upgrade_credit_system():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(sales)")
    sales_cols = [col[1] for col in cursor.fetchall()]

    extra_sales_cols = [
        ("paid_amount", "REAL DEFAULT 0"),
        ("pending_amount", "REAL DEFAULT 0"),
        ("payment_status", "TEXT DEFAULT 'Paid'"),
        ("doctor_name", "TEXT")
    ]

    for col_name, col_type in extra_sales_cols:
        if col_name not in sales_cols:
            cursor.execute(f"ALTER TABLE sales ADD COLUMN {col_name} {col_type}")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS credit_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            sale_id INTEGER,
            payment_date TEXT,
            amount REAL NOT NULL,
            payment_mode TEXT,
            remarks TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(customer_id) REFERENCES customers(id),
            FOREIGN KEY(sale_id) REFERENCES sales(id)
        )
    """)

    conn.commit()
    conn.close()

def upgrade_medicine_active_status():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("PRAGMA table_info(medicines)")
    columns = [col[1] for col in cur.fetchall()]

    if "is_active" not in columns:
        cur.execute("ALTER TABLE medicines ADD COLUMN is_active INTEGER DEFAULT 1")

    conn.commit()
    conn.close()

def upgrade_shop_settings():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("PRAGMA table_info(shop_profile)")
    existing = [col[1] for col in cur.fetchall()]

    extra_cols = [
        ("proprietor_name", "TEXT"),
        ("address_line1", "TEXT"),
        ("address_line2", "TEXT"),
        ("city", "TEXT"),
        ("state", "TEXT"),
        ("pincode", "TEXT"),
        ("email", "TEXT"),
        ("low_stock_alert", "INTEGER DEFAULT 10"),
        ("expiry_alert_days", "INTEGER DEFAULT 90")
    ]

    for col, col_type in extra_cols:
        if col not in existing:
            cur.execute(f"ALTER TABLE shop_profile ADD COLUMN {col} {col_type}")

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    upgrade_database()
    upgrade_credit_system()
    upgrade_shop_settings()
    upgrade_medicine_active_status()
    print("Database and tables created successfully.")