import shutil
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton,
    QMessageBox, QFileDialog, QFrame
)

DB_FILE = Path("database/medical_store.db")
BACKUP_DIR = Path("backups")


class BackupWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Backup / Restore")
        self.setGeometry(250, 120, 700, 420)
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet("""
            QWidget { background:#f4f6f9; font-family:Arial; }
            QFrame {
                background:white;
                border:1px solid #dfe3ea;
                border-radius:10px;
            }
            QPushButton {
                border:none;
                border-radius:6px;
                padding:12px;
                font-weight:bold;
                font-size:14px;
            }
        """)

        main = QVBoxLayout(self)

        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet("background:#12325c; border-radius:0px;")
        header_layout = QHBoxLayout(header)

        title = QLabel("💾 Backup / Restore")
        title.setStyleSheet("color:white; font-size:20px; font-weight:bold;")

        header_layout.addWidget(title)
        header_layout.addStretch()
        main.addWidget(header)

        card = QFrame()
        layout = QVBoxLayout(card)

        info = QLabel(
            "Backup se aapka pura software data safe rahega.\n"
            "Restore karne se current database replace ho jayega."
        )
        info.setStyleSheet("font-size:15px; color:#495057;")
        layout.addWidget(info)

        backup_btn = QPushButton("📦 Create Backup")
        backup_btn.setStyleSheet("background:#198754; color:white;")
        backup_btn.clicked.connect(self.create_backup)

        restore_btn = QPushButton("♻ Restore Backup")
        restore_btn.setStyleSheet("background:#dc3545; color:white;")
        restore_btn.clicked.connect(self.restore_backup)

        open_folder_btn = QPushButton("📂 Open Backup Folder")
        open_folder_btn.setStyleSheet("background:#0d6efd; color:white;")
        open_folder_btn.clicked.connect(self.open_backup_folder)

        layout.addWidget(backup_btn)
        layout.addWidget(restore_btn)
        layout.addWidget(open_folder_btn)

        main.addWidget(card)

    def create_backup(self):
        if not DB_FILE.exists():
            QMessageBox.warning(self, "Error", "Database file not found.")
            return

        BACKUP_DIR.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = BACKUP_DIR / f"medical_store_backup_{timestamp}.db"

        try:
            shutil.copy2(DB_FILE, backup_file)
            QMessageBox.information(
                self,
                "Backup Created",
                f"Backup successfully created:\n{backup_file}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Backup failed:\n{e}")

    def restore_backup(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Backup File",
            str(BACKUP_DIR),
            "Database Files (*.db)"
        )

        if not file_path:
            return

        reply = QMessageBox.question(
            self,
            "Confirm Restore",
            "Restore karne se current data replace ho jayega.\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            shutil.copy2(file_path, DB_FILE)
            QMessageBox.information(
                self,
                "Restore Complete",
                "Database restore ho gaya. App restart karna recommended hai."
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Restore failed:\n{e}")

    def open_backup_folder(self):
        BACKUP_DIR.mkdir(exist_ok=True)

        try:
            import os
            import platform
            import subprocess

            system = platform.system()

            if system == "Windows":
                os.startfile(BACKUP_DIR)
            elif system == "Darwin":
                subprocess.Popen(["open", str(BACKUP_DIR)])
            else:
                subprocess.Popen(["xdg-open", str(BACKUP_DIR)])

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unable to open folder:\n{e}")