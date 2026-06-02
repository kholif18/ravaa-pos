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
        self.setWindowTitle("Pembayaran")
        self.setModal(True)
        self.setFixedSize(400, 500)
        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
            }
            QLabel {
                color: #2d3436;
            }
            QLineEdit {
                background-color: #f8f9fa;
                border: 2px solid #dee2e6;
                border-radius: 10px;
                padding: 12px;
                color: #2d3436;
                font-size: 20px;
                font-weight: bold;
            }
            QLineEdit:focus {
                border-color: #00b894;
            }
            QPushButton {
                background-color: #f1f3f5;
                border: 1px solid #dee2e6;
                border-radius: 10px;
                padding: 12px;
                color: #2d3436;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #e9ecef;
            }
            QFrame#paymentCard {
                background-color: #f8f9fa;
                border-radius: 15px;
                border: 1px solid #dee2e6;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("💳 Selesaikan Pembayaran")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #495057;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Total Card
        total_frame = QFrame()
        total_frame.setObjectName("paymentCard")
        total_layout = QVBoxLayout(total_frame)
        total_layout.setContentsMargins(20, 20, 20, 20)
        
        total_label = QLabel("TOTAL TAGIHAN")
        total_label.setStyleSheet("font-size: 11px; font-weight: bold; color: #636e72; letter-spacing: 1px;")
        total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total_layout.addWidget(total_label)
        
        self.total_value = QLabel(f"Rp {self.total_amount:,.0f}")
        self.total_value.setStyleSheet("font-size: 32px; font-weight: 800; color: #00b894;")
        self.total_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total_layout.addWidget(self.total_value)
        
        layout.addWidget(total_frame)
        
        # Payment Input
        input_container = QVBoxLayout()
        input_container.setSpacing(8)
        
        input_label = QLabel("Jumlah Bayar (Tunai)")
        input_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #495057;")
        input_container.addWidget(input_label)
        
        self.payment_input = QLineEdit()
        self.payment_input.setText(f"{self.total_amount:,.0f}")
        self.payment_input.textChanged.connect(self.calculate_change)
        input_container.addWidget(self.payment_input)
        layout.addLayout(input_container)
        
        # Quick amounts
        quick_layout = QHBoxLayout()
        quick_layout.setSpacing(10)
        
        exact_btn = QPushButton("Uang Pas")
        exact_btn.setStyleSheet("background-color: #e3faf3; color: #00b894; border: 1px solid #00b894;")
        exact_btn.clicked.connect(self.set_exact)
        quick_layout.addWidget(exact_btn)
        
        layout.addLayout(quick_layout)
        
        # Change Display
        change_layout = QHBoxLayout()
        change_label = QLabel("KEMBALIAN")
        change_label.setStyleSheet("font-weight: bold; color: #636e72;")
        change_layout.addWidget(change_label)
        change_layout.addStretch()
        
        self.change_value = QLabel("Rp 0")
        self.change_value.setStyleSheet("font-size: 20px; font-weight: bold; color: #00b894;")
        change_layout.addWidget(self.change_value)
        layout.addLayout(change_layout)
        
        # Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        pay_btn = QPushButton("KONFIRMASI BAYAR")
        pay_btn.setStyleSheet("""
            QPushButton {
                background-color: #00b894; 
                color: white; 
                border: none;
                font-size: 15px;
                min-height: 50px;
            }
            QPushButton:hover {
                background-color: #019874;
            }
        """)
        pay_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton("BATAL")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffffff; 
                color: #ff7675; 
                border: 1px solid #ff7675;
                min-height: 50px;
            }
            QPushButton:hover {
                background-color: #fff5f5;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(pay_btn, stretch=2)
        btn_layout.addWidget(cancel_btn, stretch=1)
        layout.addLayout(btn_layout)
        
        self.payment_input.setFocus()
        self.payment_input.selectAll()
        
    def calculate_change(self):
        try:
            val = self.payment_input.text().replace(",", "")
            if not val:
                return
            payment = float(val)
            change = payment - self.total_amount
            if change >= 0:
                self.change_value.setText(f"Rp {change:,.0f}")
                self.change_value.setStyleSheet("font-size: 20px; font-weight: bold; color: #00b894;")
                self.payment_amount = payment
            else:
                self.change_value.setText(f"Kurang Rp {abs(change):,.0f}")
                self.change_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #ff7675;")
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
