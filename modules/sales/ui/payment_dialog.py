# modules/sales/ui/payment_dialog.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *

class ModernPaymentDialog(QDialog):
    def __init__(self, total_amount, parent=None):
        super().__init__(parent)
        self.total_amount = total_amount
        self.payment_amount = total_amount
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("Payment")
        self.setModal(True)
        self.setFixedSize(400, 450)
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a2e;
            }
            QLabel {
                color: #e0e0e0;
            }
            QLineEdit {
                background-color: #0f0f1a;
                border: 1px solid #2d2d44;
                border-radius: 8px;
                padding: 10px;
                color: #e0e0e0;
                font-size: 18px;
            }
            QLineEdit:focus {
                border-color: #00b894;
            }
            QPushButton {
                background-color: #16213e;
                border: none;
                border-radius: 8px;
                padding: 10px;
                color: #e0e0e0;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1f2a4e;
            }
            QFrame {
                background-color: #0f0f1a;
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("💳 Payment")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Total
        total_frame = QFrame()
        total_layout = QVBoxLayout(total_frame)
        total_layout.setContentsMargins(15, 12, 15, 12)
        
        total_label = QLabel("TOTAL")
        total_label.setStyleSheet("font-size: 12px; color: #6c757d;")
        total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total_layout.addWidget(total_label)
        
        self.total_value = QLabel(f"Rp {self.total_amount:,.0f}")
        self.total_value.setStyleSheet("font-size: 32px; font-weight: bold; color: #00b894;")
        self.total_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total_layout.addWidget(self.total_value)
        
        layout.addWidget(total_frame)
        
        # Payment input
        input_label = QLabel("Payment Amount")
        input_label.setStyleSheet("font-size: 13px; font-weight: bold; margin-top: 5px;")
        layout.addWidget(input_label)
        
        self.payment_input = QLineEdit()
        self.payment_input.setText(f"{self.total_amount:,.0f}")
        self.payment_input.textChanged.connect(self.calculate_change)
        layout.addWidget(self.payment_input)
        
        # Quick buttons
        quick_layout = QHBoxLayout()
        for p in [100, 110, 120]:
            btn = QPushButton(f"{p}%")
            btn.clicked.connect(lambda _, x=p: self.set_percentage(x))
            quick_layout.addWidget(btn)
        
        exact_btn = QPushButton("Exact")
        exact_btn.clicked.connect(self.set_exact)
        quick_layout.addWidget(exact_btn)
        layout.addLayout(quick_layout)
        
        # Change
        change_frame = QFrame()
        change_layout = QHBoxLayout(change_frame)
        change_layout.setContentsMargins(15, 10, 15, 10)
        
        change_label = QLabel("Change")
        change_label.setStyleSheet("font-weight: bold;")
        change_layout.addWidget(change_label)
        change_layout.addStretch()
        
        self.change_value = QLabel("Rp 0")
        self.change_value.setStyleSheet("font-size: 18px; font-weight: bold; color: #00b894;")
        change_layout.addWidget(self.change_value)
        
        layout.addWidget(change_frame)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        pay_btn = QPushButton("PAY NOW")
        pay_btn.setStyleSheet("background-color: #00b894; color: white; min-height: 45px;")
        pay_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("background-color: #e74c3c; color: white; min-height: 45px;")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(pay_btn, stretch=2)
        btn_layout.addWidget(cancel_btn, stretch=1)
        layout.addLayout(btn_layout)
        
        self.payment_input.setFocus()
        self.payment_input.selectAll()
        
    def calculate_change(self):
        try:
            payment = float(self.payment_input.text().replace(",", ""))
            change = payment - self.total_amount
            if change >= 0:
                self.change_value.setText(f"Rp {change:,.0f}")
                self.change_value.setStyleSheet("font-size: 18px; font-weight: bold; color: #00b894;")
                self.payment_amount = payment
            else:
                self.change_value.setText(f"Rp {abs(change):,.0f} short")
                self.change_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #e74c3c;")
                self.payment_amount = payment
        except:
            self.change_value.setText("Invalid")
            
    def set_percentage(self, percent):
        amount = self.total_amount * percent / 100
        self.payment_input.setText(f"{amount:,.0f}")
        
    def set_exact(self):
        self.payment_input.setText(f"{self.total_amount:,.0f}")
        
    def get_payment_amount(self):
        try:
            return float(self.payment_input.text().replace(",", ""))
        except:
            return self.total_amount