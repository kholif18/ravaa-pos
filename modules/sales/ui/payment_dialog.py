# modules/sales/ui/payment_dialog.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

class ModernPaymentDialog(QDialog):
    def __init__(self, total_amount, parent=None):
        super().__init__(parent)
        self.total_amount = total_amount
        self.payment_amount = total_amount
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("Pembayaran - iPOS")
        self.setModal(True)
        self.setFixedSize(450, 600)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Main container
        main_widget = QWidget()
        main_widget.setStyleSheet("""
            QWidget {
                background: #1e1e2e;
                border-radius: 20px;
            }
        """)
        layout = QVBoxLayout(main_widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header with close button
        header_layout = QHBoxLayout()
        title = QLabel("💳 PEMBAYARAN")
        title.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: #00b894;
            letter-spacing: 1px;
        """)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(35, 35)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.1);
                color: #ff7675;
                border: none;
                border-radius: 17px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #ff7675;
                color: white;
            }
        """)
        close_btn.clicked.connect(self.reject)
        header_layout.addWidget(close_btn)
        
        layout.addLayout(header_layout)
        
        # Total Card
        total_frame = QFrame()
        total_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #25253a, stop:1 #1e1e2e);
                border-radius: 15px;
                border: 2px solid #00b894;
            }
        """)
        total_frame.setFixedHeight(130)
        total_layout = QVBoxLayout(total_frame)
        total_layout.setContentsMargins(20, 20, 20, 20)
        
        total_label = QLabel("TOTAL YANG HARUS DIBAYAR")
        total_label.setStyleSheet("""
            font-size: 12px;
            font-weight: bold;
            color: #b2bec3;
            letter-spacing: 1px;
        """)
        total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total_layout.addWidget(total_label)
        
        self.total_value = QLabel(f"Rp {self.total_amount:,.0f}")
        self.total_value.setStyleSheet("""
            font-size: 42px;
            font-weight: 800;
            color: #00b894;
        """)
        self.total_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total_layout.addWidget(self.total_value)
        
        layout.addWidget(total_frame)
        
        # Payment Input
        input_container = QVBoxLayout()
        input_container.setSpacing(8)
        
        input_label = QLabel("JUMLAH BAYAR (TUNAI)")
        input_label.setStyleSheet("""
            font-size: 12px;
            font-weight: bold;
            color: #b2bec3;
            letter-spacing: 1px;
        """)
        input_container.addWidget(input_label)
        
        self.payment_input = QLineEdit()
        self.payment_input.setText(f"{self.total_amount:,.0f}")
        self.payment_input.setStyleSheet("""
            QLineEdit {
                background: #2c2c3e;
                border: 2px solid #00b894;
                border-radius: 12px;
                padding: 15px;
                color: white;
                font-size: 24px;
                font-weight: bold;
                text-align: right;
            }
            QLineEdit:focus {
                border-color: #ffa502;
            }
        """)
        self.payment_input.textChanged.connect(self.calculate_change)
        input_container.addWidget(self.payment_input)
        layout.addLayout(input_container)
        
        # Quick amounts
        quick_layout = QGridLayout()
        quick_layout.setSpacing(10)
        
        buttons = [
            ("Uang Pas", self.set_exact),
            ("+10rb", lambda: self.add_amount(10000)),
            ("+20rb", lambda: self.add_amount(20000)),
            ("+50rb", lambda: self.add_amount(50000)),
            ("+100rb", lambda: self.add_amount(100000))
        ]
        
        for i, (text, func) in enumerate(buttons):
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background: #2c2c3e;
                    color: white;
                    border: 1px solid #00b894;
                    border-radius: 10px;
                    padding: 10px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: #00b894;
                }
            """)
            btn.clicked.connect(func)
            quick_layout.addWidget(btn, i // 2, i % 2)
        
        layout.addLayout(quick_layout)
        
        # Change Display
        change_frame = QFrame()
        change_frame.setStyleSheet("""
            QFrame {
                background: #25253a;
                border-radius: 15px;
            }
        """)
        change_frame.setFixedHeight(100)
        change_layout = QVBoxLayout(change_frame)
        change_layout.setContentsMargins(20, 15, 20, 15)
        
        change_label = QLabel("KEMBALIAN")
        change_label.setStyleSheet("font-weight: bold; color: #b2bec3; font-size: 12px;")
        change_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        change_layout.addWidget(change_label)
        
        self.change_value = QLabel("Rp 0")
        self.change_value.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #00b894;
        """)
        self.change_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        change_layout.addWidget(self.change_value)
        
        layout.addWidget(change_frame)
        
        # Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        pay_btn = QPushButton("✓ KONFIRMASI BAYAR")
        pay_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #00b894, stop:1 #019874);
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 16px;
                font-weight: bold;
                min-height: 55px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #019874, stop:1 #008064);
            }
            QPushButton:pressed {
                padding-top: 2px;
            }
        """)
        pay_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton("✕ BATAL")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: #2c2c3e;
                color: #ff7675;
                border: 1px solid #ff7675;
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
                min-height: 55px;
            }
            QPushButton:hover {
                background: #ff7675;
                color: white;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(pay_btn, stretch=2)
        btn_layout.addWidget(cancel_btn, stretch=1)
        layout.addLayout(btn_layout)
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(main_widget)
        
        self.payment_input.setFocus()
        self.payment_input.selectAll()
        
    def add_amount(self, amount):
        try:
            current = float(self.payment_input.text().replace(",", ""))
            new_amount = current + amount
            self.payment_input.setText(f"{new_amount:,.0f}")
        except:
            pass
        
    def calculate_change(self):
        try:
            val = self.payment_input.text().replace(",", "")
            if not val:
                return
            payment = float(val)
            change = payment - self.total_amount
            if change >= 0:
                self.change_value.setText(f"Rp {change:,.0f}")
                self.change_value.setStyleSheet("font-size: 28px; font-weight: bold; color: #00b894;")
                self.payment_amount = payment
            else:
                self.change_value.setText(f"Kurang Rp {abs(change):,.0f}")
                self.change_value.setStyleSheet("font-size: 24px; font-weight: bold; color: #ff7675;")
                self.payment_amount = payment
        except:
            self.change_value.setText("Input Salah")
            
    def set_exact(self):
        self.payment_input.setText(f"{self.total_amount:,.0f}")
        
    def get_payment_amount(self):
        try:
            return float(self.payment_input.text().replace(",", ""))
        except:
            return self.total_amount