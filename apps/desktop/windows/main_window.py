# apps/desktop/windows/main_window.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from pathlib import Path

from apps.desktop.windows.pos_window import POSWindow


class MainWindow(QMainWindow):
    def __init__(self, user_data):
        super().__init__()
        self.current_user = user_data
        self.setup_ui()
        self.load_styles()
        
    def load_styles(self):
        """Load light theme for main window"""
        project_root = Path(__file__).parent.parent.parent.parent
        style_path = project_root / "resources" / "qss" / "light_theme.qss"
        
        if style_path.exists():
            with open(style_path, "r") as f:
                self.setStyleSheet(f.read())
        
    def setup_ui(self):
        self.setWindowTitle(f"Ravaa POS - {self.current_user['username']}")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Top menu bar
        menubar = self.create_menubar()
        layout.addWidget(menubar)
        
        # Stacked widget untuk halaman
        self.stacked = QStackedWidget()
        layout.addWidget(self.stacked)
        
        # Setup pages
        self.setup_pages()
        
        # Default ke dashboard
        self.stacked.setCurrentIndex(0)
        
    def create_menubar(self):
        bar = QWidget()
        bar.setFixedHeight(70)
        bar.setObjectName("menubar")
        bar.setStyleSheet("""
            QWidget#menubar {
                background-color: #ffffff;
                border-bottom: 1px solid #dee2e6;
            }
        """)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(30, 0, 30, 0)
        
        # Logo
        logo = QLabel("🏪 RAVAA POS")
        logo.setStyleSheet("""
            color: #00b894;
            font-size: 20px;
            font-weight: bold;
            letter-spacing: 1px;
        """)
        layout.addWidget(logo)
        
        layout.addSpacing(50)
        
        # Menu buttons
        menus = [
            ("🏠 Dashboard", 0),
            ("🛍️ POS", None, self.open_pos),
            ("📦 Inventory", 2),
            ("👥 Customers", 3),
            ("📊 Reports", 4),
            ("⚙️ Settings", 5),
        ]
        
        for item in menus:
            if len(item) == 2:
                text, index = item
                btn = QPushButton(text)
                btn.clicked.connect(lambda checked, idx=index: self.stacked.setCurrentIndex(idx))
            else:
                text, index, handler = item
                btn = QPushButton(text)
                btn.clicked.connect(handler)
            
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #495057;
                    border: none;
                    padding: 10px 20px;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #f1f3f5;
                    color: #00b894;
                    border-radius: 8px;
                }
            """)
            layout.addWidget(btn)
        
        layout.addStretch()
        
        # User info
        user_btn = QPushButton(f"👤 {self.current_user['username']}")
        user_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1f3f5;
                color: #2d3436;
                border-radius: 20px;
                padding: 8px 20px;
            }
        """)
        layout.addWidget(user_btn)
        
        # Logout
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setProperty("danger", "true")
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                border-radius: 8px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)
        
        return bar
        
    def setup_pages(self):
        # Page 0: Dashboard
        dashboard = self.create_dashboard()
        self.stacked.addWidget(dashboard)
        
        # Page 1: POS placeholder
        pos_placeholder = QWidget()
        pos_layout = QVBoxLayout(pos_placeholder)
        pos_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pos_label = QLabel("🛍️ Click POS button to start transaction")
        pos_label.setStyleSheet("font-size: 18px; color: #6c757d;")
        pos_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pos_layout.addWidget(pos_label)
        self.stacked.addWidget(pos_placeholder)
        
        # Page 2: INVENTORY - ACTIVE (bukan coming soon)
        from modules.inventory.ui.inventory_tab import InventoryTab
        self.inventory_tab = InventoryTab(self.current_user)
        self.stacked.addWidget(self.inventory_tab)
        
        # Page 3: Customers Coming Soon
        customers_soon = self.create_coming_soon("👥 Customer Management")
        self.stacked.addWidget(customers_soon)
        
        # Page 4: Reports Coming Soon
        reports_soon = self.create_coming_soon("📊 Reports & Analytics")
        self.stacked.addWidget(reports_soon)
        
        # Page 5: Settings Coming Soon
        settings_soon = self.create_coming_soon("⚙️ System Settings")
        self.stacked.addWidget(settings_soon)
        
    def create_dashboard(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        header = QLabel("📊 Dashboard")
        header.setProperty("heading", "true")
        layout.addWidget(header)
        
        # Stats grid
        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)
        
        cards = [
            ("💰 Today's Sales", "Rp 0", "#00b894"),
            ("📝 Transactions", "0", "#0984e3"),
            ("📦 Items Sold", "0", "#e17055"),
            ("⚠️ Low Stock", "0", "#e74c3c"),
        ]
        
        for i, (title, value, color) in enumerate(cards):
            card = self.create_stat_card(title, value, color)
            stats_layout.addWidget(card, 0, i)
        
        layout.addLayout(stats_layout)
        
        welcome = QLabel(f"👋 Welcome back, {self.current_user['username']}!")
        welcome.setStyleSheet("font-size: 16px; margin-top: 30px;")
        layout.addWidget(welcome)
        
        info = QLabel("💡 Click POS to start a new transaction")
        info.setStyleSheet("color: #6c757d; padding: 15px; background-color: #0f0f1a; border-radius: 10px;")
        layout.addWidget(info)
        
        layout.addStretch()
        
        return widget
        
    def create_stat_card(self, title, value, color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #dee2e6;
            }}
        """)
        card.setFixedHeight(120)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 15, 20, 15)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #636e72; font-size: 13px;")
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            color: {color};
            font-size: 28px;
            font-weight: bold;
        """)
        layout.addWidget(value_label)
        
        return card
        
    def create_coming_soon(self, title):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        icon = QLabel("🚧")
        icon.setStyleSheet("font-size: 64px;")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)
        
        label = QLabel(title)
        label.setStyleSheet("font-size: 24px; font-weight: bold; color: #6c5ce7;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        
        sub = QLabel("Coming Soon")
        sub.setStyleSheet("font-size: 14px; color: #6c757d;")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(sub)
        
        return widget
        
    def open_pos(self):
        """Open POS in fullscreen window"""
        self.hide()
        self.pos_window = POSWindow(self.current_user, self)
        self.pos_window.show()
        
    def logout(self):
        reply = QMessageBox.question(self, "Logout", "Are you sure you want to logout?",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.close()
            from modules.auth.ui.login_window import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.login_success.connect(self.relogin)
            self.login_window.show()
            
    def relogin(self, user_data):
        self.current_user = user_data
        self.setWindowTitle(f"Ravaa POS - {user_data['username']}")
        self.show()