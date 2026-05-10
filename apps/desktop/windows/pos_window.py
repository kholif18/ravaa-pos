# apps/desktop/windows/pos_window.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from pathlib import Path

from modules.sales.ui.pos_tab import ModernPOSTab


class POSWindow(QMainWindow):
    """Fullscreen POS Window - Dark Theme"""
    
    def __init__(self, current_user, parent=None):
        super().__init__(parent)
        self.current_user = current_user
        self.parent_window = parent
        self.setup_ui()
        self.load_styles()
        
    def setup_ui(self):
        self.setWindowTitle("Ravaa POS - Transaction Mode")
        self.setWindowState(Qt.WindowState.WindowFullScreen)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Top bar
        top_bar = self.create_top_bar()
        layout.addWidget(top_bar)
        
        # POS Tab (full)
        self.pos_tab = ModernPOSTab(self.current_user, self)
        layout.addWidget(self.pos_tab)
        
        # Shortcuts
        QShortcut(QKeySequence("Escape"), self).activated.connect(self.exit_fullscreen)
        QShortcut(QKeySequence("Ctrl+F"), self).activated.connect(self.toggle_fullscreen)
        QShortcut(QKeySequence("F1"), self).activated.connect(self.show_help)
        
    def create_top_bar(self):
        bar = QWidget()
        bar.setFixedHeight(60)
        bar.setObjectName("topBar")
        bar.setStyleSheet("""
            QWidget#topBar {
                background-color: #0f0f1a;
                border-bottom: 1px solid #2d2d44;
            }
        """)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 20, 0)
        
        # Back button
        back_btn = QPushButton("← Back to Main Menu")
        back_btn.setProperty("primary", "true")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c5ce7;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #5b4bc4;
            }
        """)
        back_btn.clicked.connect(self.back_to_main)
        layout.addWidget(back_btn)
        
        layout.addStretch()
        
        # Title
        title = QLabel("🛍️ POINT OF SALE")
        title.setProperty("title", "true")
        title.setStyleSheet("font-size: 18px; letter-spacing: 2px;")
        layout.addWidget(title)
        
        layout.addStretch()
        
        # User info
        user_frame = QFrame()
        user_layout = QHBoxLayout(user_frame)
        user_layout.setContentsMargins(0, 0, 0, 0)
        
        user_icon = QLabel("👤")
        user_icon.setStyleSheet("font-size: 14px;")
        user_layout.addWidget(user_icon)
        
        user_label = QLabel(self.current_user['username'])
        user_label.setStyleSheet("color: #a0a0a0; font-weight: 500;")
        user_layout.addWidget(user_label)
        
        layout.addWidget(user_frame)
        
        # Fullscreen toggle
        fs_btn = QPushButton("⛶")
        fs_btn.setFixedSize(36, 36)
        fs_btn.setToolTip("Toggle Fullscreen (Ctrl+F)")
        fs_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #2d2d44;
                border-radius: 18px;
            }
        """)
        fs_btn.clicked.connect(self.toggle_fullscreen)
        layout.addWidget(fs_btn)
        
        # Help button
        help_btn = QPushButton("?")
        help_btn.setFixedSize(36, 36)
        help_btn.setToolTip("Help (F1)")
        help_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2d2d44;
                border-radius: 18px;
            }
        """)
        help_btn.clicked.connect(self.show_help)
        layout.addWidget(help_btn)
        
        return bar
        
    def load_styles(self):
        """Load QSS styles from resources/qss/"""
        # Get project root path (4 levels up from this file)
        project_root = Path(__file__).parent.parent.parent.parent
        
        # Load dark theme
        dark_theme_path = project_root / "resources" / "qss" / "dark_theme.qss"
        if dark_theme_path.exists():
            with open(dark_theme_path, "r") as f:
                self.setStyleSheet(f.read())
        else:
            print(f"Warning: Dark theme not found at {dark_theme_path}")
        
        # Load POS specific theme (optional, will be applied to POS tab)
        pos_theme_path = project_root / "resources" / "qss" / "pos_theme.qss"
        if pos_theme_path.exists():
            with open(pos_theme_path, "r") as f:
                self.pos_tab.setStyleSheet(f.read())
                
    def back_to_main(self):
        self.close()
        if self.parent_window:
            self.parent_window.show()
            
    def exit_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.close()
            
    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
            
    def show_help(self):
        QMessageBox.information(self, "Shortcuts", """
            <div style="text-align: center;">
                <h3>Keyboard Shortcuts</h3>
                <p><b>ESC</b> - Exit Fullscreen / Close</p>
                <p><b>Ctrl+F</b> - Toggle Fullscreen</p>
                <p><b>F1</b> - Show Help</p>
                <p><b>Enter</b> - Checkout (when cart not empty)</p>
                <p><b>F5</b> - Refresh Products</p>
            </div>
        """)