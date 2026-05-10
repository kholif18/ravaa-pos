import sys
from PyQt6.QtWidgets import QApplication

from database.base import Base
from database.db import engine
import database.models  # penting: register semua model

from database.seed import seed_roles, seed_admin

from modules.auth.ui.login_window import LoginWindow
from apps.desktop.windows.main_window import MainWindow


def init_db():
    Base.metadata.create_all(bind=engine)


def main():

    # =========================================
    # 1. INIT DATABASE (WAJIB DI AWAL)
    # =========================================
    init_db()

    # =========================================
    # 2. SEED DATA (URUTAN PENTING)
    # =========================================
    seed_roles()
    seed_admin()

    # =========================================
    # 3. START APP
    # =========================================
    app = QApplication(sys.argv)
    # login_window = LoginWindow()

    # app.main_window = None
    
    # def on_login_success(user_data):
    #     app.main_window = MainWindow(user_data)
    #     app.main_window.show()
    #     login_window.close()

    # login_window.login_success.connect(on_login_success)

    # login_window.show()

    # =========================================
    # DEV MODE: BYPASS LOGIN TOTAL
    # =========================================
    user_data = {
        "id": "dev",
        "username": "developer",
        "full_name": "Developer",
        "role_id": 1,
        "role_name": "admin"
    }

    app.main_window = MainWindow(user_data)
    app.main_window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()