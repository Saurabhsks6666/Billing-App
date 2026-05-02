import sys
from PyQt6.QtWidgets import QApplication
from app.login import LoginWindow

from database.db import (
    create_tables,
    upgrade_database,
    upgrade_credit_system,
    upgrade_shop_settings,
    upgrade_medicine_active_status
)

create_tables()
upgrade_database()
upgrade_credit_system()
upgrade_shop_settings()
upgrade_medicine_active_status()

app = QApplication(sys.argv)

window = LoginWindow()
window.show()

sys.exit(app.exec())
