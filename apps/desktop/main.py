# apps/desktop/main.py
import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from modules.auth.ui.login_window import LoginWindow
from apps.desktop.windows.main_window import MainWindow


def load_global_style(app):
    """Load global dark theme from resources/qss/"""
    # Cari project root (4 level up dari file ini: apps/desktop/main.py)
    project_root = Path(__file__).parent.parent.parent
    style_path = project_root / "resources" / "qss" / "dark_theme.qss"
    
    if style_path.exists():
        try:
            with open(style_path, "r") as f:
                app.setStyleSheet(f.read())
            print(f"✅ Loaded dark theme from {style_path}")
        except Exception as e:
            print(f"❌ Error loading style: {e}")
    else:
        print(f"⚠️ Style file not found: {style_path}")
        print(f"   Current file: {__file__}")
        print(f"   Project root: {project_root}")
        print(f"   Expected path: {style_path}")


def main():
    app = QApplication(sys.argv)
    
    # Set Fusion style sebagai base
    app.setStyle('Fusion')
    
    # Load global dark theme
    load_global_style(app)
    
    login_window = LoginWindow()
    
    def on_login_success(user_data):
        main_window = MainWindow(user_data)
        main_window.show()
        login_window.close()
        
    login_window.login_success.connect(on_login_success)
    login_window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()