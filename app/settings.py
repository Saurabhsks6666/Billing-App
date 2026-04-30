from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLineEdit, QPushButton, QMessageBox, QFrame,
    QFileDialog, QTextEdit
)
from database.db import get_connection


class SettingsWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Shop Settings")
        self.setGeometry(220, 70, 900, 720)
        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background:#f5f7fb;
                font-family: Arial;
                color:#0f2747;
            }
            QFrame {
                background:white;
                border:1px solid #d9e2ef;
                border-radius:10px;
            }
            QLabel {
                font-size:13px;
                font-weight:bold;
                color:#253b5b;
            }
            QLineEdit {
                height:34px;
                padding-left:10px;
                border:1px solid #d5dce8;
                border-radius:6px;
                background:#ffffff;
                font-size:13px;
            }
            QTextEdit {
                border:1px solid #d5dce8;
                border-radius:6px;
                background:#ffffff;
                font-size:13px;
            }
            QPushButton {
                border:none;
                border-radius:6px;
                padding:10px 18px;
                font-weight:bold;
                font-size:13px;
            }
        """)

        main = QVBoxLayout(self)
        main.setContentsMargins(20, 20, 20, 20)
        main.setSpacing(15)

        page_title = QLabel("Shop Settings")
        page_title.setStyleSheet("font-size:22px; font-weight:bold; color:#0f2747;")
        main.addWidget(page_title)

        shop_card = QFrame()
        shop_layout = QVBoxLayout(shop_card)
        shop_layout.setContentsMargins(18, 18, 18, 18)

        title = QLabel("Shop / Pharmacy Details")
        title.setStyleSheet("font-size:16px; font-weight:bold;")
        shop_layout.addWidget(title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)

        self.shop_name = QLineEdit()
        self.shop_name.setPlaceholderText("e.g. Sharma Medical Store")

        self.proprietor_name = QLineEdit()
        self.proprietor_name.setPlaceholderText("Owner name")

        self.address_line1 = QLineEdit()
        self.address_line1.setPlaceholderText("Shop no, street name")

        self.address_line2 = QLineEdit()
        self.address_line2.setPlaceholderText("Area, landmark")

        self.city = QLineEdit()
        self.city.setPlaceholderText("City")

        self.state = QLineEdit()
        self.state.setPlaceholderText("State")

        self.pincode = QLineEdit()
        self.pincode.setPlaceholderText("000000")

        self.phone = QLineEdit()
        self.phone.setPlaceholderText("+91 XXXXX XXXXX")

        self.email = QLineEdit()
        self.email.setPlaceholderText("email@example.com")

        self.drug_license = QLineEdit()
        self.drug_license.setPlaceholderText("DL-XXXXXXXX")

        self.gstin = QLineEdit()
        self.gstin.setPlaceholderText("22AAAAA0000A1Z5")

        self.low_stock_alert = QLineEdit()
        self.low_stock_alert.setPlaceholderText("10")

        self.expiry_alert_days = QLineEdit()
        self.expiry_alert_days.setPlaceholderText("90")

        self.footer_note = QLineEdit()
        self.footer_note.setPlaceholderText("Thank you for your purchase. Get well soon!")

        def add_field(label, widget, row, col, colspan=1):
            grid.addWidget(QLabel(label), row, col)
            grid.addWidget(widget, row + 1, col, 1, colspan)

        add_field("SHOP NAME *", self.shop_name, 0, 0)
        add_field("PROPRIETOR NAME", self.proprietor_name, 0, 1)

        add_field("ADDRESS LINE 1", self.address_line1, 2, 0, 2)
        add_field("ADDRESS LINE 2", self.address_line2, 4, 0, 2)

        add_field("CITY", self.city, 6, 0)
        add_field("STATE", self.state, 6, 1)
        add_field("PINCODE", self.pincode, 6, 2)

        add_field("PHONE", self.phone, 8, 0)
        add_field("EMAIL", self.email, 8, 1)
        add_field("DRUG LICENSE NO", self.drug_license, 8, 2)

        add_field("GSTIN", self.gstin, 10, 0)
        add_field("LOW STOCK ALERT QTY", self.low_stock_alert, 10, 1)
        add_field("EXPIRY ALERT DAYS", self.expiry_alert_days, 10, 2)

        add_field("BILL FOOTER NOTE", self.footer_note, 12, 0, 3)

        shop_layout.addLayout(grid)

        save_btn = QPushButton("💾 Save Settings")
        save_btn.setStyleSheet("background:#078b5b; color:white;")
        save_btn.clicked.connect(self.save_settings)

        btn_row = QHBoxLayout()
        btn_row.addWidget(save_btn)
        btn_row.addStretch()

        shop_layout.addLayout(btn_row)
        main.addWidget(shop_card)

        import_card = QFrame()
        import_layout = QVBoxLayout(import_card)
        import_layout.setContentsMargins(18, 18, 18, 18)

        import_title = QLabel("📊 Import Medicines from Excel")
        import_title.setStyleSheet("font-size:16px; font-weight:bold;")
        import_layout.addWidget(import_title)

        info = QTextEdit()
        info.setReadOnly(True)
        info.setFixedHeight(120)
        info.setText(
            "How to import medicines:\n\n"
            "1. Download the template Excel file.\n"
            "2. Fill medicine data from row 2 onwards.\n"
            "3. Upload the file here.\n"
            "4. Medicines will be added to stock automatically."
        )
        info.setStyleSheet("background:#eaf2ff; color:#174ea6; padding:8px;")
        import_layout.addWidget(info)

        btns = QHBoxLayout()

        download_btn = QPushButton("⬇ Download Template")
        download_btn.setStyleSheet("background:#0d6efd; color:white;")
        download_btn.clicked.connect(self.download_template)

        upload_btn = QPushButton("⬆ Upload Excel")
        upload_btn.setStyleSheet("background:#198754; color:white;")
        upload_btn.clicked.connect(self.upload_excel)

        btns.addWidget(download_btn)
        btns.addWidget(upload_btn)
        btns.addStretch()

        import_layout.addLayout(btns)
        main.addWidget(import_card)

    def load_settings(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                shop_name, owner_name, address, phone, gstin,
                drug_license, footer_note,
                proprietor_name, address_line1, address_line2,
                city, state, pincode, email,
                low_stock_alert, expiry_alert_days
            FROM shop_profile
            WHERE id=1
        """)

        row = cur.fetchone()
        conn.close()

        if not row:
            return

        self.shop_name.setText(row[0] or "")
        self.proprietor_name.setText(row[7] or row[1] or "")
        self.address_line1.setText(row[8] or row[2] or "")
        self.address_line2.setText(row[9] or "")
        self.city.setText(row[10] or "")
        self.state.setText(row[11] or "")
        self.pincode.setText(row[12] or "")
        self.phone.setText(row[3] or "")
        self.email.setText(row[13] or "")
        self.gstin.setText(row[4] or "")
        self.drug_license.setText(row[5] or "")
        self.footer_note.setText(row[6] or "")
        self.low_stock_alert.setText(str(row[14] or 10))
        self.expiry_alert_days.setText(str(row[15] or 90))

    def save_settings(self):
        if not self.shop_name.text().strip():
            QMessageBox.warning(self, "Error", "Shop name required.")
            return

        try:
            low_stock = int(self.low_stock_alert.text() or 10)
            expiry_days = int(self.expiry_alert_days.text() or 90)
        except:
            QMessageBox.warning(self, "Error", "Low stock and expiry alert must be numbers.")
            return

        full_address = ", ".join(filter(None, [
            self.address_line1.text().strip(),
            self.address_line2.text().strip(),
            self.city.text().strip(),
            self.state.text().strip(),
            self.pincode.text().strip()
        ]))

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                UPDATE shop_profile
                SET shop_name=?,
                    owner_name=?,
                    proprietor_name=?,
                    address=?,
                    address_line1=?,
                    address_line2=?,
                    city=?,
                    state=?,
                    pincode=?,
                    phone=?,
                    email=?,
                    gstin=?,
                    drug_license=?,
                    footer_note=?,
                    low_stock_alert=?,
                    expiry_alert_days=?
                WHERE id=1
            """, (
                self.shop_name.text().strip(),
                self.proprietor_name.text().strip(),
                self.proprietor_name.text().strip(),
                full_address,
                self.address_line1.text().strip(),
                self.address_line2.text().strip(),
                self.city.text().strip(),
                self.state.text().strip(),
                self.pincode.text().strip(),
                self.phone.text().strip(),
                self.email.text().strip(),
                self.gstin.text().strip(),
                self.drug_license.text().strip(),
                self.footer_note.text().strip(),
                low_stock,
                expiry_days
            ))

            conn.commit()
            QMessageBox.information(self, "Success", "Settings saved successfully.")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Settings save failed:\n{e}")

        finally:
            conn.close()

    def download_template(self):
        try:
            import pandas as pd

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Template",
                "medicine_import_template.xlsx",
                "Excel Files (*.xlsx)"
            )

            if not file_path:
                return

            if not file_path.endswith(".xlsx"):
                file_path += ".xlsx"

            columns = [
                "Medicine Name", "Salt Composition", "Company", "Category",
                "Pack Size", "Batch No", "Expiry Date YYYY-MM-DD", "HSN Code",
                "MRP", "Purchase Price", "Selling Price", "GST %",
                "Current Stock", "Min Stock", "Rack Location"
            ]

            df = pd.DataFrame(columns=columns)
            df.to_excel(file_path, index=False)

            QMessageBox.information(self, "Success", f"Template saved:\n{file_path}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Template creation failed:\n{e}")

    def upload_excel(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Excel File",
            "",
            "Excel Files (*.xlsx *.xls)"
        )

        if not file_path:
            return

        try:
            import pandas as pd

            df = pd.read_excel(file_path)
            df.columns = [str(col).strip() for col in df.columns]

            required_columns = [
                "Medicine Name",
                "Company",
                "Category",
                "Batch No",
                "Expiry Date YYYY-MM-DD",
                "MRP",
                "Purchase Price",
                "Selling Price",
                "GST %",
                "Current Stock",
                "Min Stock"
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                QMessageBox.warning(
                    self,
                    "Missing Columns",
                    "Required columns missing:\n" + "\n".join(missing_columns)
                )
                return

            conn = get_connection()
            cur = conn.cursor()

            added_count = 0
            updated_count = 0
            failed_rows = []

            for index, row in df.iterrows():
                try:
                    medicine_name = str(row["Medicine Name"]).strip()
                    company = str(row["Company"]).strip()
                    category = str(row["Category"]).strip()
                    batch_no = str(row["Batch No"]).strip()
                    expiry_date = str(row["Expiry Date YYYY-MM-DD"]).strip()

                    mrp = float(row["MRP"])
                    purchase_price = float(row["Purchase Price"])
                    selling_price = float(row["Selling Price"])
                    gst_percent = float(row["GST %"])
                    quantity = int(row["Current Stock"])
                    min_stock = int(row["Min Stock"])

                    salt_composition = str(row.get("Salt Composition", "")).strip()
                    pack_size = str(row.get("Pack Size", "")).strip()
                    rack_location = str(row.get("Rack Location", "")).strip()
                    hsn_code = str(row.get("HSN Code", "")).strip()

                    cur.execute("""
                        SELECT id FROM medicines
                        WHERE name=? AND company=?
                    """, (medicine_name, company))

                    medicine = cur.fetchone()

                    if medicine:
                        medicine_id = medicine[0]

                        cur.execute("""
                            UPDATE medicines
                            SET category=?,
                                hsn_code=?,
                                gst_percent=?,
                                min_stock=?,
                                salt_composition=?,
                                pack_size=?,
                                rack_location=?
                            WHERE id=?
                        """, (
                            category,
                            hsn_code,
                            gst_percent,
                            min_stock,
                            salt_composition,
                            pack_size,
                            rack_location,
                            medicine_id
                        ))

                    else:
                        cur.execute("""
                            INSERT INTO medicines
                            (
                                name, company, category, hsn_code,
                                gst_percent, min_stock,
                                salt_composition, pack_size, rack_location
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            medicine_name,
                            company,
                            category,
                            hsn_code,
                            gst_percent,
                            min_stock,
                            salt_composition,
                            pack_size,
                            rack_location
                        ))

                        medicine_id = cur.lastrowid
                        added_count += 1

                    cur.execute("""
                        SELECT id, quantity
                        FROM medicine_batches
                        WHERE medicine_id=? AND batch_no=?
                    """, (medicine_id, batch_no))

                    batch = cur.fetchone()

                    if batch:
                        batch_id = batch[0]

                        cur.execute("""
                            UPDATE medicine_batches
                            SET quantity = quantity + ?,
                                expiry_date=?,
                                mrp=?,
                                purchase_price=?,
                                selling_price=?
                            WHERE id=?
                        """, (
                            quantity,
                            expiry_date,
                            mrp,
                            purchase_price,
                            selling_price,
                            batch_id
                        ))

                        updated_count += 1

                    else:
                        cur.execute("""
                            INSERT INTO medicine_batches
                            (
                                medicine_id, batch_no, expiry_date,
                                mrp, purchase_price, selling_price, quantity
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (
                            medicine_id,
                            batch_no,
                            expiry_date,
                            mrp,
                            purchase_price,
                            selling_price,
                            quantity
                        ))

                        batch_id = cur.lastrowid
                        added_count += 1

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
                        "IMPORT",
                        quantity,
                        "Imported from Excel"
                    ))

                except Exception as row_error:
                    failed_rows.append(f"Row {index + 2}: {row_error}")

            conn.commit()
            conn.close()

            message = (
                f"Import completed successfully.\n\n"
                f"Added Records: {added_count}\n"
                f"Updated Records: {updated_count}\n"
                f"Failed Rows: {len(failed_rows)}"
            )

            if failed_rows:
                message += "\n\nErrors:\n" + "\n".join(failed_rows[:10])

            QMessageBox.information(self, "Import Result", message)

        except Exception as e:
            QMessageBox.critical(
                self,
                "Import Failed",
                f"Unable to import file:\n{e}"
            )