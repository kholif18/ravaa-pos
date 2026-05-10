# modules/auth/ui/login_window.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *

from apps.desktop.controllers.auth_controller import AuthController

class LoginWindow(QMainWindow):
    login_success = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.auth_controller = AuthController()
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("POS Login")
        self.setFixedSize(400, 300)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Title
        title = QLabel("POS System Login")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Form
        form = QFormLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        
        form.addRow("Username:", self.username_input)
        form.addRow("Password:", self.password_input)
        layout.addLayout(form)
        
        # Login button
        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self.handle_login)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                padding: 10px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        layout.addWidget(self.login_btn)
        
        # Error label
        self.error_label = QLabel()
        self.error_label.setStyleSheet("color: red;")
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.error_label)
        
        layout.addStretch()
        
    def handle_login(self):
        self.login_btn.setEnabled(False)
        self.error_label.setText("")

        try:
            username = self.username_input.text()
            password = self.password_input.text()

            if not username or not password:
                self.error_label.setText("Username dan password harus diisi")
                return

            result = self.auth_controller.login(username, password)

            if result["success"]:
                self.login_success.emit(result["data"])
                self.close()
            else:
                self.error_label.setText(result["message"])

        finally:
            self.login_btn.setEnabled(True)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.handle_login()
        else:
            super().keyPressEvent(event)