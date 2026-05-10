# modules/sales/ui/pos_tab.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from functools import partial
from pathlib import Path

from apps.desktop.controllers.product_controller import ProductController
from apps.desktop.controllers.sales_controller import SalesController


class ModernPOSTab(QWidget):
    """Modern POS Tab - Dark Theme"""
    
    def __init__(self, current_user, main_window):
        super().__init__()
        self.current_user = current_user
        self.main_window = main_window
        self.product_controller = ProductController()
        self.sales_controller = SalesController()
        self.cart_items = []
        self.current_category = "all"
        self.setup_ui()
        self.load_products()
        
    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # LEFT PANEL - Products (65%)
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, stretch=65)
        
        # RIGHT PANEL - Cart (35%)
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, stretch=35)
        
    def create_left_panel(self):
        panel = QWidget()
        panel.setObjectName("leftPanel")
        panel.setStyleSheet("""
            QWidget#leftPanel {
                background-color: #1a1a2e;
                border-right: 1px solid #2d2d44;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header = QLabel("🛍️ PRODUCTS")
        header.setProperty("heading", "true")
        layout.addWidget(header)
        
        # Search Bar
        search_frame = QFrame()
        search_frame.setStyleSheet("""
            QFrame {
                background-color: #0f0f1a;
                border-radius: 10px;
                border: 1px solid #2d2d44;
            }
        """)
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(15, 8, 15, 8)
        
        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("font-size: 14px;")
        search_layout.addWidget(search_icon)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name, barcode, or SKU...")
        self.search_input.setStyleSheet("border: none; background: transparent;")
        self.search_input.textChanged.connect(self.on_search)
        search_layout.addWidget(self.search_input)
        
        clear_btn = QPushButton("✕")
        clear_btn.setFixedSize(28, 28)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d44;
                border-radius: 14px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #e74c3c;
            }
        """)
        clear_btn.clicked.connect(self.clear_search)
        search_layout.addWidget(clear_btn)
        
        layout.addWidget(search_frame)
        
        # Category Bar
        self.category_layout = QHBoxLayout()
        self.category_layout.setSpacing(10)
        self.category_layout.setContentsMargins(0, 0, 0, 0)
        
        # Add All Products button
        all_btn = self.create_category_btn("All", "all", "#6c5ce7")
        self.category_layout.addWidget(all_btn)
        
        # Category buttons container
        category_widget = QWidget()
        category_widget.setLayout(self.category_layout)
        
        category_scroll = QScrollArea()
        category_scroll.setWidgetResizable(True)
        category_scroll.setFixedHeight(50)
        category_scroll.setStyleSheet("border: none; background: transparent;")
        category_scroll.setWidget(category_widget)
        layout.addWidget(category_scroll)
        
        # Products Grid
        self.grid_scroll = QScrollArea()
        self.grid_scroll.setWidgetResizable(True)
        self.grid_scroll.setStyleSheet("border: none; background: transparent;")
        
        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(15)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        
        self.grid_scroll.setWidget(self.grid_widget)
        layout.addWidget(self.grid_scroll)
        
        return panel
        
    def create_category_btn(self, text, cat_id, color):
        btn = QPushButton(text)
        btn.setProperty("category", cat_id)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 20px;
                padding: 6px 18px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                opacity: 0.85;
            }}
        """)
        btn.clicked.connect(lambda: self.filter_by_category(cat_id))
        return btn
        
    def create_right_panel(self):
        panel = QWidget()
        panel.setObjectName("rightPanel")
        panel.setStyleSheet("""
            QWidget#rightPanel {
                background-color: #1a1a2e;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Cart Header
        header = QLabel("🛒 CURRENT ORDER")
        header.setProperty("title", "true")
        layout.addWidget(header)
        
        # Cart Table
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(["Item", "Qty", "Price", "Total"])
        self.cart_table.horizontalHeader().setStretchLastSection(True)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cart_table.setShowGrid(False)
        self.cart_table.setStyleSheet("""
            QTableWidget {
                background-color: #0f0f1a;
                border-radius: 10px;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #2d2d44;
            }
        """)
        layout.addWidget(self.cart_table)
        
        # Total Section
        total_frame = QFrame()
        total_frame.setStyleSheet("""
            QFrame {
                background-color: #0f0f1a;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        total_layout = QHBoxLayout(total_frame)
        
        total_label = QLabel("TOTAL")
        total_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        total_layout.addWidget(total_label)
        
        total_layout.addStretch()
        
        self.total_amount = QLabel("Rp 0")
        self.total_amount.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #00b894;
        """)
        total_layout.addWidget(self.total_amount)
        
        layout.addWidget(total_frame)
        
        # Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.checkout_btn = QPushButton("💳 PAY NOW")
        self.checkout_btn.setProperty("primary", "true")
        self.checkout_btn.setMinimumHeight(55)
        self.checkout_btn.clicked.connect(self.checkout)
        
        clear_btn = QPushButton("🗑️ CLEAR")
        clear_btn.setProperty("danger", "true")
        clear_btn.setMinimumHeight(55)
        clear_btn.clicked.connect(self.clear_cart)
        
        btn_layout.addWidget(self.checkout_btn, stretch=2)
        btn_layout.addWidget(clear_btn, stretch=1)
        layout.addLayout(btn_layout)
        
        # Info
        info = QLabel("💡 Click product to add | Use +/- to adjust")
        info.setStyleSheet("color: #6c757d; font-size: 11px; margin-top: 10px;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)
        
        layout.addStretch()
        
        return panel
        
    def create_product_card(self, product):
        card = QPushButton()
        card.setFixedSize(170, 150)
        card.setProperty("productCard", True)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.setStyleSheet("""
            QPushButton {
                background-color: #0f0f1a;
                border: 1px solid #2d2d44;
                border-radius: 10px;
            }
            QPushButton:hover {
                border-color: #00b894;
                background-color: #16213e;
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)
        
        icon = QLabel("📦")
        icon.setStyleSheet("font-size: 32px;")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)
        
        name = QLabel(product['name'][:20])
        name.setStyleSheet("font-weight: bold; font-size: 12px;")
        name.setWordWrap(True)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name)
        
        price = QLabel(f"Rp {product['sell_price']:,.0f}")
        price.setStyleSheet("color: #00b894; font-weight: bold; font-size: 14px;")
        price.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(price)
        
        stock = product.get('stock', 0)
        if stock <= 0:
            stock_label = QLabel("OUT OF STOCK")
            stock_label.setStyleSheet("color: #e74c3c; font-size: 10px;")
        elif stock <= 5:
            stock_label = QLabel(f"⚠️ Low: {int(stock)}")
            stock_label.setStyleSheet("color: #f39c12; font-size: 10px;")
        else:
            stock_label = QLabel(f"Stock: {int(stock)}")
            stock_label.setStyleSheet("color: #6c757d; font-size: 10px;")
        stock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(stock_label)
        
        card.clicked.connect(partial(self.add_to_cart, product))
        return card
        
    def load_products(self):
        search = self.search_input.text().strip()
        result = self.product_controller.get_all_products(search)
        
        if not result["success"]:
            return
            
        products = result["data"]
        
        # Clear grid
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        row, col = 0, 0
        max_cols = 4
        
        for product in products:
            card = self.create_product_card(product)
            self.grid_layout.addWidget(card, row, col)
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
                
    def add_to_cart(self, product):
        for item in self.cart_items:
            if item["product_id"] == product["id"]:
                item["quantity"] += 1
                self.update_cart()
                return
                
        self.cart_items.append({
            "product_id": product["id"],
            "name": product["name"],
            "sell_price": product["sell_price"],
            "quantity": 1
        })
        self.update_cart()
        
    def update_cart(self):
        self.cart_table.setObjectName("cartTable") 
        self.cart_table.setRowCount(len(self.cart_items))
        total = 0
        
        for row, item in enumerate(self.cart_items):
            subtotal = item["sell_price"] * item["quantity"]
            total += subtotal
            
            # Name
            name_item = QTableWidgetItem(item["name"])
            name_item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            
            # Qty with buttons
            qty_widget = QWidget()
            qty_layout = QHBoxLayout(qty_widget)
            qty_layout.setContentsMargins(0, 0, 0, 0)
            qty_layout.setSpacing(5)
            
            minus = QPushButton("-")
            minus.setFixedSize(26, 26)
            minus.setStyleSheet("background-color: #e74c3c; border-radius: 13px;")
            minus.clicked.connect(lambda _, r=row: self.decrease_qty(r))
            
            qty = QLabel(str(item["quantity"]))
            qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            qty.setFixedWidth(35)
            qty.setStyleSheet("font-weight: bold;")
            
            plus = QPushButton("+")
            plus.setFixedSize(26, 26)
            plus.setStyleSheet("background-color: #00b894; border-radius: 13px;")
            plus.clicked.connect(lambda _, r=row: self.increase_qty(r))
            
            qty_layout.addWidget(minus)
            qty_layout.addWidget(qty)
            qty_layout.addWidget(plus)
            
            # Price
            price_item = QTableWidgetItem(f"Rp {item['sell_price']:,.0f}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            # Subtotal
            subtotal_item = QTableWidgetItem(f"Rp {subtotal:,.0f}")
            subtotal_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            self.cart_table.setItem(row, 0, name_item)
            self.cart_table.setCellWidget(row, 1, qty_widget)
            self.cart_table.setItem(row, 2, price_item)
            self.cart_table.setItem(row, 3, subtotal_item)
            
        self.total_amount.setText(f"Rp {total:,.0f}")
        self.cart_table.resizeColumnToContents(0)
        self.cart_table.setColumnWidth(1, 100)
        
    def increase_qty(self, row):
        self.cart_items[row]["quantity"] += 1
        self.update_cart()
        
    def decrease_qty(self, row):
        if self.cart_items[row]["quantity"] > 1:
            self.cart_items[row]["quantity"] -= 1
        else:
            self.cart_items.pop(row)
        self.update_cart()
        
    def clear_cart(self):
        if self.cart_items:
            reply = QMessageBox.question(self, "Clear Cart", "Clear all items?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.cart_items = []
                self.update_cart()
                
    def on_search(self):
        self.load_products()
        
    def clear_search(self):
        self.search_input.clear()
        self.load_products()
        
    def filter_by_category(self, category):
        self.current_category = category
        self.load_products()
        
    def checkout(self):
        if not self.cart_items:
            QMessageBox.warning(self, "Error", "Cart is empty!")
            return
            
        total = sum(i["sell_price"] * i["quantity"] for i in self.cart_items)
        
        from modules.sales.ui.payment_dialog import ModernPaymentDialog
        dialog = ModernPaymentDialog(total, self)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            amount = dialog.get_payment_amount()
            if amount < total:
                QMessageBox.warning(self, "Error", f"Insufficient! Need Rp {total - amount:,.0f}")
                return
                
            items = [{
                "product_id": i["product_id"],
                "name": i["name"],
                "price": i["sell_price"],
                "quantity": i["quantity"]
            } for i in self.cart_items]
            
            result = self.sales_controller.checkout(
                cashier_id=self.current_user["id"],
                cart_items=items,
                payment_amount=amount,
                payment_method="CASH"
            )
            
            if result["success"]:
                QMessageBox.information(self, "Success", 
                    f"Transaction #{result['invoice_number']}\nTotal: Rp {total:,.0f}\nChange: Rp {amount - total:,.0f}")
                self.clear_cart()
                self.load_products()
            else:
                QMessageBox.warning(self, "Error", result["message"])