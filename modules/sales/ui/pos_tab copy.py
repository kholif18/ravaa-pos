# modules/sales/ui/pos_tab.py
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from functools import partial
from pathlib import Path

from apps.desktop.controllers.product_controller import ProductController
from apps.desktop.controllers.sales_controller import SalesController


class ModernPOSTab(QWidget):
    """Professional POS Interface - iPOS/CID Inspired"""
    
    def __init__(self, current_user, main_window):
        super().__init__()
        self.current_user = current_user
        self.main_window = main_window
        self.product_controller = ProductController()
        self.sales_controller = SalesController()
        self.cart_items = []
        self.current_category = "all"
        self.setup_ui()
        self.setup_shortcuts()
        self.load_products()
        
    def setup_shortcuts(self):
        # F10 for Checkout
        pay_shortcut = QShortcut(QKeySequence("F10"), self)
        pay_shortcut.activated.connect(self.checkout)
        
        # F2 for Search focus
        search_shortcut = QShortcut(QKeySequence("F2"), self)
        search_shortcut.activated.connect(lambda: self.search_input.setFocus())
        
        # F5 for Refresh
        refresh_shortcut = QShortcut(QKeySequence("F5"), self)
        refresh_shortcut.activated.connect(self.load_products)
        
    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # LEFT PANEL - Products & Navigation (70%)
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, stretch=70)
        
        # RIGHT PANEL - Cart, Totals & Actions (30%)
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, stretch=30)
        
    def create_left_panel(self):
        panel = QWidget()
        panel.setObjectName("leftPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Top Bar: Search & Customer
        top_bar = QHBoxLayout()
        
        # Search Frame
        search_frame = QFrame()
        search_frame.setObjectName("searchFrame")
        search_frame.setFixedHeight(50)
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(15, 0, 15, 0)
        
        search_icon = QLabel("🔍")
        search_layout.addWidget(search_icon)
        
        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setPlaceholderText("Search products (F2)...")
        self.search_input.textChanged.connect(self.on_search)
        search_layout.addWidget(self.search_input)
        
        top_bar.addWidget(search_frame, stretch=2)
        
        # Customer Selection (Simplified)
        cust_frame = QFrame()
        cust_frame.setObjectName("customerFrame")
        cust_frame.setFixedHeight(50)
        cust_layout = QHBoxLayout(cust_frame)
        cust_layout.setContentsMargins(15, 0, 15, 0)
        
        cust_icon = QLabel("👤")
        cust_layout.addWidget(cust_icon)
        
        self.cust_label = QLabel("Walk-in Customer")
        self.cust_label.setStyleSheet("font-weight: bold;")
        cust_layout.addWidget(self.cust_label)
        
        cust_layout.addStretch()
        cust_btn = QPushButton("Ubah")
        cust_btn.setFixedSize(70, 30)
        cust_btn.setStyleSheet("font-size: 11px; background-color: #f1f3f5; color: #495057; border: 1px solid #dee2e6;")
        cust_layout.addWidget(cust_btn)
        
        top_bar.addWidget(cust_frame, stretch=1)
        layout.addLayout(top_bar)
        
        # Categories
        cat_scroll = QScrollArea()
        cat_scroll.setFixedHeight(60)
        cat_scroll.setWidgetResizable(True)
        cat_scroll.setStyleSheet("background: transparent;")
        
        self.cat_widget = QWidget()
        self.cat_layout = QHBoxLayout(self.cat_widget)
        self.cat_layout.setContentsMargins(0, 0, 0, 0)
        self.cat_layout.setSpacing(10)
        
        # Add 'All' category
        self.add_category_btn("All Products", "all")
        # Add some mock categories for visual representation
        for c in ["Food", "Beverage", "Snacks", "Electronics", "Household"]:
            self.add_category_btn(c, c.lower())
            
        cat_scroll.setWidget(self.cat_widget)
        layout.addWidget(cat_scroll)
        
        # Products Grid
        self.grid_scroll = QScrollArea()
        self.grid_scroll.setWidgetResizable(True)
        self.grid_scroll.setStyleSheet("background: transparent;")
        
        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(15)
        self.grid_layout.setContentsMargins(0, 10, 0, 10)
        
        self.grid_scroll.setWidget(self.grid_widget)
        layout.addWidget(self.grid_scroll)
        
        return panel
        
    def add_category_btn(self, name, cat_id):
        btn = QPushButton(name)
        btn.setProperty("categoryBtn", "true")
        if cat_id == self.current_category:
            btn.setProperty("active", "true")
        btn.clicked.connect(lambda: self.filter_by_category(cat_id))
        self.cat_layout.addWidget(btn)
        
    def create_right_panel(self):
        panel = QWidget()
        panel.setObjectName("rightPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 1. Cart Header
        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet("background-color: #f8f9fa; border-bottom: 1px solid #dee2e6;")
        h_layout = QHBoxLayout(header)
        title = QLabel("🛒 KERANJANG BELANJA")
        title.setStyleSheet("font-weight: bold; font-size: 13px; color: #495057;")
        h_layout.addWidget(title)
        h_layout.addStretch()
        h_layout.addWidget(QLabel("Invoice: #000123"))
        layout.addWidget(header)
        
        # 2. Cart Table (Receipt Style)
        self.cart_table = QTableWidget()
        self.cart_table.setObjectName("cartTable")
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(["Item", "Qty", "Price", "Total"])
        self.cart_table.horizontalHeader().setStretchLastSection(True)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cart_table.setShowGrid(False)
        self.cart_table.horizontalHeader().setStyleSheet("background-color: #0f0f1a; font-weight: bold;")
        layout.addWidget(self.cart_table, stretch=1)
        
        # 3. Totals Area
        totals_frame = QFrame()
        totals_frame.setObjectName("totalsFrame")
        t_layout = QVBoxLayout(totals_frame)
        t_layout.setSpacing(10)
        
        # Subtotal
        sub_layout = QHBoxLayout()
        sub_layout.addWidget(QLabel("Subtotal"))
        sub_layout.addStretch()
        self.subtotal_label = QLabel("Rp 0")
        sub_layout.addWidget(self.subtotal_label)
        t_layout.addLayout(sub_layout)
        
        # Discount (Placeholder)
        disc_layout = QHBoxLayout()
        disc_layout.addWidget(QLabel("Discount (0%)"))
        disc_layout.addStretch()
        disc_layout.addWidget(QLabel("Rp 0"))
        t_layout.addLayout(disc_layout)
        
        # Total
        total_layout = QHBoxLayout()
        total_lbl = QLabel("TOTAL DUE")
        total_lbl.setObjectName("totalLabel")
        total_layout.addWidget(total_lbl)
        total_layout.addStretch()
        self.total_amount = QLabel("Rp 0")
        self.total_amount.setObjectName("totalAmount")
        total_layout.addWidget(self.total_amount)
        t_layout.addLayout(total_layout)
        
        layout.addWidget(totals_frame)
        
        # 4. Action Grid
        action_widget = QWidget()
        action_widget.setObjectName("actionGrid")
        a_layout = QGridLayout(action_widget)
        a_layout.setSpacing(10)
        
        # Pay Button (Large)
        self.pay_btn = QPushButton("💳 PAY (F10)")
        self.pay_btn.setProperty("actionBtn", "true")
        self.pay_btn.setProperty("color", "teal")
        self.pay_btn.setFixedHeight(80)
        self.pay_btn.clicked.connect(self.checkout)
        a_layout.addWidget(self.pay_btn, 0, 0, 1, 2)
        
        # Hold
        hold_btn = QPushButton("⏸ HOLD")
        hold_btn.setProperty("actionBtn", "true")
        hold_btn.setProperty("color", "orange")
        a_layout.addWidget(hold_btn, 1, 0)
        
        # Customer
        cust_btn = QPushButton("👥 CUST")
        cust_btn.setProperty("actionBtn", "true")
        cust_btn.setProperty("color", "purple")
        a_layout.addWidget(cust_btn, 1, 1)
        
        # Clear
        clear_btn = QPushButton("🗑 CLEAR")
        clear_btn.setProperty("actionBtn", "true")
        clear_btn.setProperty("color", "red")
        clear_btn.clicked.connect(self.clear_cart)
        a_layout.addWidget(clear_btn, 2, 0)
        
        # More
        more_btn = QPushButton("⚙ MORE")
        more_btn.setProperty("actionBtn", "true")
        more_btn.setProperty("color", "purple")
        a_layout.addWidget(more_btn, 2, 1)
        
        layout.addWidget(action_widget)
        
        return panel
        
    def create_product_card(self, product):
        card = QPushButton()
        card.setProperty("productCard", "true")
        card.setFixedSize(160, 140)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)
        
        # Icon/Image placeholder
        icon = QLabel("📦")
        icon.setStyleSheet("font-size: 32px;")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)
        
        # Name
        name = QLabel(product['name'][:30])
        name.setObjectName("prodName")
        name.setWordWrap(True)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name)
        
        # Price
        price = QLabel(f"Rp {product['sell_price']:,.0f}")
        price.setObjectName("prodPrice")
        price.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(price)
        
        # Stock
        stock = product.get('stock', 0)
        stock_label = QLabel(f"Stock: {int(stock)}")
        stock_label.setStyleSheet("font-size: 10px; color: #a0a0a0;")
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
        max_cols = 5
        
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
        self.cart_table.setRowCount(len(self.cart_items))
        total = 0
        
        for row, item in enumerate(self.cart_items):
            subtotal = item["sell_price"] * item["quantity"]
            total += subtotal
            
            # Name
            name_item = QTableWidgetItem(item["name"])
            name_item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            
            # Qty (Better display)
            qty_widget = QWidget()
            qty_layout = QHBoxLayout(qty_widget)
            qty_layout.setContentsMargins(5, 0, 5, 0)
            qty_layout.setSpacing(4)
            
            minus = QPushButton("-")
            minus.setFixedSize(22, 22)
            minus.setStyleSheet("background-color: #f1f3f5; border: 1px solid #dee2e6; border-radius: 11px; color: #2d3436;")
            minus.clicked.connect(lambda _, r=row: self.decrease_qty(r))
            
            qty = QLabel(str(item["quantity"]))
            qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            qty.setFixedWidth(25)
            qty.setStyleSheet("font-weight: bold; color: #2d3436;")
            
            plus = QPushButton("+")
            plus.setFixedSize(22, 22)
            plus.setStyleSheet("background-color: #00b894; border: none; border-radius: 11px; color: white;")
            plus.clicked.connect(lambda _, r=row: self.increase_qty(r))
            
            qty_layout.addWidget(minus)
            qty_layout.addWidget(qty)
            qty_layout.addWidget(plus)
            
            # Price
            price_item = QTableWidgetItem(f"{item['sell_price']:,.0f}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            # Subtotal
            subtotal_item = QTableWidgetItem(f"{subtotal:,.0f}")
            subtotal_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            subtotal_item.setForeground(QColor("#00b894"))
            font = QFont()
            font.setBold(True)
            subtotal_item.setFont(font)
            
            self.cart_table.setItem(row, 0, name_item)
            self.cart_table.setCellWidget(row, 1, qty_widget)
            self.cart_table.setItem(row, 2, price_item)
            self.cart_table.setItem(row, 3, subtotal_item)
            
        self.subtotal_label.setText(f"Rp {total:,.0f}")
        self.total_amount.setText(f"Rp {total:,.0f}")
        
        # Adjust column widths
        self.cart_table.setColumnWidth(0, 120)
        self.cart_table.setColumnWidth(1, 80)
        self.cart_table.setColumnWidth(2, 70)
        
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
            reply = QMessageBox.question(self, "Clear Cart", "Clear all items in current transaction?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.cart_items = []
                self.update_cart()
                
    def on_search(self):
        self.load_products()
        
    def filter_by_category(self, category):
        self.current_category = category
        # Update button styles
        for i in range(self.cat_layout.count()):
            btn = self.cat_layout.itemAt(i).widget()
            if isinstance(btn, QPushButton):
                if btn.text().lower() == category or (category == "all" and "all" in btn.text().lower()):
                    btn.setProperty("active", "true")
                else:
                    btn.setProperty("active", "false")
                btn.style().unpolish(btn)
                btn.style().polish(btn)
        self.load_products()
        
    def checkout(self):
        if not self.cart_items:
            QMessageBox.warning(self, "Error", "Cannot checkout empty cart!")
            return
            
        total = sum(i["sell_price"] * i["quantity"] for i in self.cart_items)
        
        from modules.sales.ui.payment_dialog import ModernPaymentDialog
        dialog = ModernPaymentDialog(total, self)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            amount = dialog.get_payment_amount()
            if amount < total:
                QMessageBox.warning(self, "Error", f"Insufficient payment! Need Rp {total - amount:,.0f} more.")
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
                    f"Transaction Success!\n\nInvoice: {result['invoice_number']}\nTotal: Rp {total:,.0f}\nChange: Rp {amount - total:,.0f}")
                self.cart_items = []
                self.update_cart()
                self.load_products()
            else:
                QMessageBox.warning(self, "Error", result["message"])
