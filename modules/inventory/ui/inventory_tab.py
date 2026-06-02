# modules/inventory/ui/inventory_tab.py
import uuid
from pathlib import Path

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

from apps.desktop.controllers.product_controller import ProductController


class InventoryTab(QWidget):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.product_controller = ProductController()
        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        title = QLabel("📦 Inventory Management")
        title.setProperty("heading", "true")
        layout.addWidget(title)

        # Search Bar
        search_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setPlaceholderText("Search by name, barcode, or SKU...")
        self.search_input.textChanged.connect(self.load_products)
        search_layout.addWidget(self.search_input, stretch=2)
        
        self.add_btn = QPushButton("➕ Add Product")
        self.add_btn.setObjectName("addButton")
        self.add_btn.clicked.connect(self.add_product_dialog)
        search_layout.addWidget(self.add_btn)
        
        layout.addLayout(search_layout)

        # Product Table
        self.table = QTableWidget()
        self.table.setObjectName("productTable")
        self.table.verticalHeader().setDefaultSectionSize(45)
        self.table.verticalHeader().setVisible(False)
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "SKU", "Barcode", "Name", "Price", "Stock", "Actions"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)

    def load_products(self):
        search_term = self.search_input.text().strip()
        result = self.product_controller.get_all_products(search_term)
        
        if not result["success"]:
            self.status_label.setText(f"❌ Error: {result['message']}")
            return
            
        products = result["data"]
        self.table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            # SKU
            self.table.setItem(row, 0, QTableWidgetItem(product.get("sku", "-")))
            
            # Barcode
            barcode = product.get("barcode") or "-"
            self.table.setItem(row, 1, QTableWidgetItem(barcode))
            
            # Name
            self.table.setItem(row, 2, QTableWidgetItem(product["name"]))
            
            # Price
            price_text = f"Rp {product['sell_price']:,.0f}"
            self.table.setItem(row, 3, QTableWidgetItem(price_text))
            
            # Stock dengan warna (dynamic, tetap di Python karena conditional)
            stock_item = QTableWidgetItem(str(int(product["stock"])))
            stock = product["stock"]
            min_stock = product.get("min_stock", 5)
            
            if stock <= 0:
                stock_item.setBackground(QColor(80, 50, 50))
                stock_item.setForeground(QColor(255, 100, 100))
            elif stock <= min_stock:
                stock_item.setBackground(QColor(80, 60, 30))
                stock_item.setForeground(QColor(255, 200, 100))
            self.table.setItem(row, 4, stock_item)
            
            # Actions Widget
            actions_widget = QWidget()
            actions_widget.setStyleSheet("background: transparent; border: none;")
            
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(5, 2, 5, 2)
            actions_layout.setSpacing(6)
            
            # Edit button
            edit_btn = QPushButton("✏️")
            edit_btn.setProperty("actionType", "edit")
            edit_btn.setFixedSize(25, 25)
            edit_btn.setToolTip("Edit Product")
            edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            edit_btn.clicked.connect(lambda checked, p=product: self.edit_product_dialog(p))
            
            # Stock button
            stock_btn = QPushButton("📦")
            stock_btn.setProperty("actionType", "stock")
            stock_btn.setFixedSize(25, 25)
            stock_btn.setToolTip("Adjust Stock")
            stock_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            stock_btn.clicked.connect(lambda checked, p=product: self.adjust_stock_dialog(p))
            
            # Delete button
            delete_btn = QPushButton("🗑️")
            delete_btn.setProperty("actionType", "delete")
            delete_btn.setFixedSize(25, 25)
            delete_btn.setToolTip("Delete Product")
            delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            delete_btn.clicked.connect(lambda checked, p=product: self.delete_product(p))
            
            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(stock_btn)
            actions_layout.addWidget(delete_btn)
            actions_layout.addStretch()
            
            self.table.setCellWidget(row, 5, actions_widget)
        
        self.status_label.setText(f"✅ {len(products)} products found")
        self.resize_columns()

    def resize_columns(self):
        self.table.setColumnWidth(0, 100)   # SKU
        self.table.setColumnWidth(1, 150)   # Barcode
        self.table.setColumnWidth(2, 280)   # Name
        self.table.setColumnWidth(3, 120)   # Price
        self.table.setColumnWidth(4, 80)    # Stock
        self.table.setColumnWidth(5, 90)   # Actions

    def add_product_dialog(self):
        """Add Product Dialog"""
        dialog = QDialog(self)
        dialog.setObjectName("addProductDialog")
        dialog.setWindowTitle("Add Product")
        dialog.setModal(True)
        dialog.setFixedSize(700, 700)  # Diperlebar dari 550x600 menjadi 700x700
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(30, 25, 30, 25)  # Margin kiri-kanan diperlebar
        layout.setSpacing(20)
        
        # Title
        title = QLabel("➕ Add New Product")
        title.setProperty("dialogTitle", "true")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)
        
        scroll_widget = QWidget()
        scroll_form = QFormLayout(scroll_widget)
        scroll_form.setSpacing(15)  # Tambah spacing
        scroll_form.setContentsMargins(10, 10, 20, 10)  # Margin kanan diperlebar
        
        # Helper function untuk membuat input dengan lebar penuh
        def create_input(placeholder=""):
            inp = QLineEdit()
            inp.setProperty("dialogInput", "true")
            inp.setPlaceholderText(placeholder)
            inp.setMinimumHeight(35)  # Tinggi minimal
            inp.setMinimumWidth(300)  # Lebar minimal input
            return inp
        
        # SKU Field
        sku_input = create_input("Kosongkan untuk auto-generate")
        sku_input.setToolTip("Biarkan kosong untuk generate SKU otomatis")
        scroll_form.addRow("SKU:", sku_input)
        
        # Hint SKU
        hint = QLabel("💡 Biarkan SKU kosong untuk generate otomatis (PRD0001, PRD0002...)")
        hint.setProperty("hint", "true")
        hint.setWordWrap(True)  # Biar hint bisa wrap
        scroll_form.addRow("", hint)
        
        # Name
        name_input = create_input("Nama produk")
        scroll_form.addRow("Nama Produk *:", name_input)
        
        # Barcode
        barcode_input = create_input("Barcode (optional)")
        scroll_form.addRow("Barcode:", barcode_input)
        
        # Sell Price
        price_input = create_input("0")
        price_input.setValidator(QDoubleValidator(0, 999999999, 0))
        scroll_form.addRow("Harga Jual *:", price_input)
        
        # Cost Price
        cost_input = create_input("0")
        cost_input.setValidator(QDoubleValidator(0, 999999999, 0))
        scroll_form.addRow("Harga Modal:", cost_input)
        
        # Stock
        stock_input = create_input("0")
        stock_input.setValidator(QIntValidator(0, 999999))
        scroll_form.addRow("Stok Awal:", stock_input)
        
        # Min Stock
        min_stock_input = create_input("0")
        min_stock_input.setValidator(QIntValidator(0, 999999))
        scroll_form.addRow("Minimal Stok:", min_stock_input)
        
        # Unit - menggunakan QComboBox dengan style yang sama
        unit_input = QComboBox()
        unit_input.setProperty("dialogCombo", "true")
        unit_input.setMinimumHeight(35)
        unit_input.setMinimumWidth(300)
        unit_input.addItems(["pcs", "kg", "gram", "liter", "pack", "box", "sachet", "bottle"])
        scroll_form.addRow("Unit:", unit_input)
        
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        save_btn = QPushButton("💾 Save Product")
        save_btn.setProperty("saveButton", "true")
        save_btn.setMinimumHeight(40)
        save_btn.setMinimumWidth(120)
        
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setProperty("cancelButton", "true")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setMinimumWidth(120)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        def save():
            name = name_input.text().strip()
            price_text = price_input.text().strip()
            
            if not name:
                QMessageBox.warning(dialog, "Error", "Nama produk harus diisi")
                return
            if not price_text:
                QMessageBox.warning(dialog, "Error", "Harga jual harus diisi")
                return
            
            sku = sku_input.text().strip().upper() if sku_input.text().strip() else None
            
            result = self.product_controller.create_product(
                name=name,
                sku=sku,
                sell_price=float(price_text),
                barcode=barcode_input.text().strip() or None,
                cost_price=float(cost_input.text().strip() or 0),
                stock=int(stock_input.text().strip() or 0),
                min_stock=int(min_stock_input.text().strip() or 0),
                unit=unit_input.currentText()
            )
            
            if result["success"]:
                QMessageBox.information(dialog, "Success", 
                    f"✅ Produk '{name}' berhasil ditambahkan!\nSKU: {result['data']['sku']}")
                dialog.accept()
                self.load_products()
            else:
                QMessageBox.warning(dialog, "Error", result["message"])
        
        save_btn.clicked.connect(save)
        cancel_btn.clicked.connect(dialog.reject)
        name_input.setFocus()
        
        dialog.exec()

    def edit_product_dialog(self, product):
        """Edit Product Dialog"""
        dialog = QDialog(self)
        dialog.setObjectName("editProductDialog")
        dialog.setWindowTitle(f"Edit Product - {product['name']}")
        dialog.setModal(True)
        dialog.setFixedSize(600, 500)  # Diperlebar dari 500x450
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("✏️ Edit Product")
        title.setProperty("dialogTitle", "true")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Form
        form = QFormLayout()
        form.setSpacing(15)
        
        # Helper untuk input dengan lebar penuh
        def create_input(value="", placeholder=""):
            inp = QLineEdit(value)
            inp.setProperty("dialogInput", "true")
            inp.setPlaceholderText(placeholder)
            inp.setMinimumHeight(35)
            inp.setMinimumWidth(350)  # Lebar minimal input
            return inp
        
        # SKU Field (readonly)
        sku_input = QLineEdit(product.get("sku", ""))
        sku_input.setProperty("readonly", "true")
        sku_input.setReadOnly(True)
        sku_input.setMinimumHeight(35)
        sku_input.setMinimumWidth(350)
        form.addRow("SKU:", sku_input)
        
        # Name
        name_input = create_input(product['name'])
        form.addRow("Nama Produk *:", name_input)
        
        # Barcode
        barcode_input = create_input(product.get('barcode') or "")
        form.addRow("Barcode:", barcode_input)
        
        # Sell Price
        price_input = create_input(str(product['sell_price']))
        price_input.setValidator(QDoubleValidator(0, 999999999, 0))
        form.addRow("Harga Jual *:", price_input)
        
        # Cost Price
        cost_input = create_input(str(product.get('cost_price', 0)))
        cost_input.setValidator(QDoubleValidator(0, 999999999, 0))
        form.addRow("Harga Modal:", cost_input)
        
        layout.addLayout(form)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        save_btn = QPushButton("💾 Update Product")
        save_btn.setProperty("saveButton", "true")
        save_btn.setMinimumHeight(40)
        save_btn.setMinimumWidth(120)
        
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setProperty("cancelButton", "true")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setMinimumWidth(120)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        def update():
            name = name_input.text().strip()
            price_text = price_input.text().strip()
            
            if not name:
                QMessageBox.warning(dialog, "Error", "Nama produk harus diisi")
                return
            if not price_text:
                QMessageBox.warning(dialog, "Error", "Harga jual harus diisi")
                return
            
            result = self.product_controller.update_product(
                product_id=product['id'],
                name=name,
                barcode=barcode_input.text().strip() or None,
                sell_price=float(price_text),
                cost_price=float(cost_input.text().strip() or 0)
            )
            
            if result["success"]:
                QMessageBox.information(dialog, "Success", f"✅ Produk '{name}' berhasil diupdate!")
                dialog.accept()
                self.load_products()
            else:
                QMessageBox.warning(dialog, "Error", result["message"])
        
        save_btn.clicked.connect(update)
        cancel_btn.clicked.connect(dialog.reject)
        name_input.setFocus()
        
        dialog.exec()

    def adjust_stock_dialog(self, product):
        """Adjust Stock Dialog"""
        dialog = QDialog(self)
        dialog.setObjectName("adjustStockDialog")
        dialog.setWindowTitle(f"Adjust Stock - {product['name']}")
        dialog.setModal(True)
        dialog.setFixedSize(550, 450)  # Diperlebar dari 450x380
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("📦 Adjust Stock")
        title.setProperty("dialogTitle", "true")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Product info frame
        info_frame = QFrame()
        info_frame.setObjectName("infoFrame")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(10)
        
        product_name = QLabel(f"Product: {product['name']}")
        product_name.setStyleSheet("font-weight: bold; font-size: 12px;")
        info_layout.addWidget(product_name)
        
        current_stock = QLabel(f"Current Stock: {int(product['stock'])}")
        current_stock.setProperty("stockValue", "true")
        current_stock.setStyleSheet("color: #2196F3; font-weight: bold;")
        info_layout.addWidget(current_stock)
        
        layout.addWidget(info_frame)
        
        # Form
        form = QFormLayout()
        form.setSpacing(15)
        
        new_stock_input = QLineEdit()
        new_stock_input.setProperty("dialogInput", "true")
        new_stock_input.setPlaceholderText("Enter new stock quantity")
        new_stock_input.setValidator(QIntValidator(0, 999999))
        new_stock_input.setMinimumHeight(35)
        new_stock_input.setMinimumWidth(350)
        form.addRow("New Stock:", new_stock_input)
        
        note_input = QLineEdit()
        note_input.setProperty("dialogInput", "true")
        note_input.setPlaceholderText("Reason for adjustment (optional)")
        note_input.setMinimumHeight(35)
        note_input.setMinimumWidth(350)
        form.addRow("Note:", note_input)
        
        layout.addLayout(form)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        save_btn = QPushButton("📦 Adjust Stock")
        save_btn.setProperty("saveButton", "true")
        save_btn.setMinimumHeight(40)
        save_btn.setMinimumWidth(120)
        
        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setProperty("cancelButton", "true")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setMinimumWidth(120)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        def adjust():
            new_stock_text = new_stock_input.text().strip()
            if not new_stock_text:
                QMessageBox.warning(dialog, "Error", "Please enter new stock quantity")
                return
                
            new_stock = int(new_stock_text)
            
            from database.session import SessionLocal
            from database.services.inventory_service import InventoryService
            
            db = SessionLocal()
            try:
                InventoryService.adjust_stock(
                    db=db,
                    product_id=product['id'],
                    new_qty=new_stock,
                    note=note_input.text().strip() or None
                )
                db.commit()
                QMessageBox.information(dialog, "Success", 
                    f"Stock adjusted from {int(product['stock'])} to {new_stock}")
                dialog.accept()
                self.load_products()
            except Exception as e:
                db.rollback()
                QMessageBox.warning(dialog, "Error", str(e))
            finally:
                db.close()
        
        save_btn.clicked.connect(adjust)
        cancel_btn.clicked.connect(dialog.reject)
        new_stock_input.setFocus()
        
        dialog.exec()

    def delete_product(self, product):
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete {product['name']}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            from database.session import SessionLocal
            from database.repositories.product_repository import ProductRepository
            
            db = SessionLocal()
            try:
                product_obj = ProductRepository.get_by_id(db, product['id'])
                if product_obj:
                    product_obj.is_active = False
                    db.commit()
                    QMessageBox.information(self, "Success", f"Product {product['name']} deleted!")
                    self.load_products()
            except Exception as e:
                db.rollback()
                QMessageBox.warning(self, "Error", str(e))
            finally:
                db.close()