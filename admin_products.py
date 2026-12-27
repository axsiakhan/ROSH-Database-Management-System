from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QHBoxLayout,
                             QLabel, QLineEdit, QListWidget, QPushButton, QSpinBox,
                             QTextEdit, QVBoxLayout, QWidget)

import db
import theme

size_suggestions=["52","54", "56", "58", "Small", "Medium", "Large", "Free"]


class CategoryDialog(QDialog):

    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Manage categories")
        self.setMinimumSize(520, 460)
        self.categories=[]

        layout=QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(8)
        title=QLabel("Categories")
        title.setObjectName("section")
        layout.addWidget(title)

        self.list=QListWidget()
        layout.addWidget(self.list, 1)

        self.name=QLineEdit()
        self.name.setPlaceholderText("Category name, e.g. Abayas")
        self.description=QLineEdit()
        self.description.setPlaceholderText("Short description (optional)")
        layout.addWidget(theme.fieldLabel("Name"))
        layout.addWidget(self.name)
        layout.addWidget(theme.fieldLabel("Description"))
        layout.addWidget(self.description)

        self.message=QLabel("")
        layout.addWidget(self.message)
        buttons=QHBoxLayout()
        self.addCartButton=QPushButton("Add new")
        self.addCartButton.setObjectName("primary")
        self.saveButton=QPushButton("Save changes to selected")
        close=QPushButton("Close")
        buttons.addWidget(self.addCartButton)
        buttons.addWidget(self.saveButton)
        buttons.addStretch()
        buttons.addWidget(close)
        layout.addLayout(buttons)

        self.list.currentRowChanged.connect(self.onPick)
        self.addCartButton.clicked.connect(self.addCategory)
        self.saveButton.clicked.connect(self.saveCategory)
        close.clicked.connect(self.accept)
        self.load()

    def load(self):
        self.categories=db.fetchAll("SELECT CategoryID, CategoryName, Description "
                                       "FROM CATEGORY ORDER BY CategoryID")
        self.list.clear()
        for c in self.categories:
            self.list.addItem(c["CategoryName"])

    def onPick(self, row):
        if 0 <= row < len(self.categories):
            self.name.setText(self.categories[row]["CategoryName"])
            self.description.setText(self.categories[row]["Description"] or "")

    def addCategory(self):
        name=self.name.text().strip()
        if not name:
            theme.setMessage(self.message, "Please type a category name.", ok=False)
            return
        try:
            db.insert("INSERT INTO CATEGORY (CategoryName, Description) VALUES (?, ?)",
                      (name, self.description.text().strip() or None))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.load()
        theme.setMessage(self.message, f"Category '{name}' added.", ok=True)

    def saveCategory(self):
        row=self.list.currentRow()
        name=self.name.text().strip()
        if row < 0 or not name:
            theme.setMessage(self.message, "Pick a category in the list and type its name.", ok=False)
            return
        try:
            db.execute("UPDATE CATEGORY SET CategoryName = ?, Description = ? WHERE CategoryID = ?",
                       (name, self.description.text().strip() or None, self.categories[row]["CategoryID"]))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.load()
        self.list.setCurrentRow(row)
        theme.setMessage(self.message, "Category updated.", ok=True)


class ProductManagementPage(QWidget):
    def __init__(self, admin):
        super().__init__()
        self.setObjectName("page")
        self.admin=admin
        self.rows=[]
        self.shown=[]

        layout=QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Product Management",
                                          "Add products, set prices and keep stock per size up to date."))
        body=QHBoxLayout()
        body.setSpacing(16)

        form=theme.Card(padding=20, spacing=6)
        form.setFixedWidth(360)

        self.name=QLineEdit()
        self.name.setPlaceholderText("e.g. Rimal | Black Formal Abaya")
        self.category=QComboBox()
        self.manageCategories=QPushButton("Edit")
        self.description=QTextEdit()
        self.description.setFixedHeight(76)
        self.description.setPlaceholderText("Fabric, finish, fit ...")
        self.price=QDoubleSpinBox()
        self.price.setRange(0, 1_000_000)
        self.price.setDecimals(0)
        self.price.setSingleStep(100)
        self.price.setPrefix("Rs. ")
        self.price.setGroupSeparatorShown(True)
        self.size=QComboBox()
        self.size.setEditable(True)
        self.size.addItems(size_suggestions)
        self.stock=QSpinBox()
        self.stock.setRange(0, 9999)
        self.active=QCheckBox("Product is active (shown to customers)")
        self.active.setChecked(True)

        form.body.addWidget(theme.fieldLabel("Product name"))
        form.body.addWidget(self.name)
        form.body.addWidget(theme.fieldLabel("Category"))
        catRow=QHBoxLayout()
        catRow.addWidget(self.category, 1)
        catRow.addWidget(self.manageCategories)
        form.body.addLayout(catRow)
        form.body.addWidget(theme.fieldLabel("Description"))
        form.body.addWidget(self.description)
        smallRow=QHBoxLayout()
        smallRow.setSpacing(10)
        for text, widget in [("Price", self.price), ("Size", self.size), ("Stock", self.stock)]:
            column=QVBoxLayout()
            column.setSpacing(4)
            column.addWidget(theme.fieldLabel(text))
            column.addWidget(widget)
            smallRow.addLayout(column, 1)
        form.body.addLayout(smallRow)
        form.body.addSpacing(4)
        form.body.addWidget(self.active)
        form.body.addSpacing(8)

        buttons=QHBoxLayout()
        buttons.setSpacing(8)
        self.addCartButton=QPushButton("ADD")
        self.addCartButton.setObjectName("primary")
        self.updateButton=QPushButton("UPDATE")
        self.deleteButton=QPushButton("DELETE")
        self.deleteButton.setObjectName("danger")
        for b in (self.addCartButton, self.updateButton, self.deleteButton):
            b.setMinimumHeight(40)
            buttons.addWidget(b)
        form.body.addLayout(buttons)
        self.clearButton=QPushButton("Clear form")
        self.clearButton.setObjectName("link")
        form.body.addWidget(self.clearButton, alignment=Qt.AlignmentFlag.AlignLeft)
        self.message=QLabel("")
        form.body.addWidget(self.message)
        form.body.addStretch()
        body.addWidget(form)

        card=theme.Card(padding=16, spacing=10)
        self.search=QLineEdit()
        self.search.setPlaceholderText("Filter the list by product or category ...")
        card.body.addWidget(self.search)
        self.table=theme.makeTable(["ID", "Product", "Size", "Price", "Stock", "Status"],
                                      stretchColumn=1, rowHeight=42)
        card.body.addWidget(self.table, 1)
        body.addWidget(card, 1)
        layout.addLayout(body, 1)

        self.manageCategories.clicked.connect(self.openCategories)
        self.search.textChanged.connect(self.fillTable)
        self.table.itemSelectionChanged.connect(self.onSelect)
        self.addCartButton.clicked.connect(self.addProduct)
        self.updateButton.clicked.connect(self.updateProduct)
        self.deleteButton.clicked.connect(self.deleteProduct)
        self.clearButton.clicked.connect(self.clearForm)
        self.setButtons()

    
    def refresh(self):
        self.message.clear()
        self.loadCategories()
        self.loadRows()

    def loadCategories(self):
        current=self.category.currentData()
        self.category.clear()
        for c in db.fetchAll("SELECT CategoryID, CategoryName FROM CATEGORY ORDER BY CategoryID"):
            self.category.addItem(c["CategoryName"], c["CategoryID"])
        index=self.category.findData(current)
        if index >= 0:
            self.category.setCurrentIndex(index)

    def loadRows(self, selectVariantId=None):
        try:
            self.rows=db.fetchAll(
                "SELECT p.ProductID, v.VariantID, p.ProductName, p.Description, p.Price, p.IsActive, "
                "       p.CategoryID, c.CategoryName, v.Size, v.StockQuantity "
                "FROM PRODUCT p "
                "JOIN CATEGORY c ON c.CategoryID = p.CategoryID "
                "JOIN PRODUCT_VARIANT v ON v.ProductID = p.ProductID "
                "ORDER BY p.ProductID, v.VariantID")
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.fillTable(selectVariantId=selectVariantId)

    def fillTable(self, *_args, selectVariantId=None):
        text=self.search.text().strip().lower()
        self.shown=[r for r in self.rows
                      if text in r["ProductName"].lower() or text in r["CategoryName"].lower()]
        self.table.setRowCount(len(self.shown))
        for row, r in enumerate(self.shown):
            self.table.setItem(row, 0, theme.tableItem(r["VariantID"]))
            self.table.setItem(row, 1, theme.tableItem(r["ProductName"], bold=True))
            self.table.setItem(row, 2, theme.tableItem(r["Size"]))
            self.table.setItem(row, 3, theme.tableItem(theme.money(r["Price"]), align="right"))
            low=r["StockQuantity"] <= 2
            self.table.setItem(row, 4, theme.tableItem(r["StockQuantity"], align="right",
                                                        bold=low, color=theme.RED if low else None))
            if r["IsActive"]:
                self.table.setItem(row, 5, theme.tableItem("Active", color=theme.GREEN, bold=True))
            else:
                self.table.setItem(row, 5, theme.tableItem("Inactive", color=theme.MUTED, bold=True))
            if r["VariantID"] == selectVariantId:
                self.table.selectRow(row)
        self.onSelect()

    def selectedRow(self):
        rows=self.table.selectionModel().selectedRows()
        return self.shown[rows[0].row()] if rows else None

    def onSelect(self):
        r=self.selectedRow()
        self.setButtons()
        if r is None:
            return
        self.name.setText(r["ProductName"])
        self.category.setCurrentIndex(max(0, self.category.findData(r["CategoryID"])))
        self.description.setPlainText(r["Description"] or "")
        self.price.setValue(float(r["Price"]))
        self.size.setCurrentText(r["Size"])
        self.stock.setValue(r["StockQuantity"])
        self.active.setChecked(bool(r["IsActive"]))

    def setButtons(self):
        selected=self.selectedRow() is not None
        self.updateButton.setEnabled(selected)
        self.deleteButton.setEnabled(selected)

    def clearForm(self):
        self.table.clearSelection()
        self.name.clear()
        self.description.clear()
        self.price.setValue(0)
        self.size.setCurrentIndex(0)
        self.stock.setValue(0)
        self.active.setChecked(True)
        self.message.clear()

    def readForm(self):
        data={"name": self.name.text().strip(),
                "category_id": self.category.currentData(),
                "description": self.description.toPlainText().strip() or None,
                "price": self.price.value(),
                "size": self.size.currentText().strip(),
                "stock": self.stock.value(),
                "active": 1 if self.active.isChecked() else 0}
        if not data["name"]:
            theme.setMessage(self.message, "Please enter a product name.", ok=False)
        elif data["category_id"] is None:
            theme.setMessage(self.message, "Please choose a category.", ok=False)
        elif not data["size"]:
            theme.setMessage(self.message, "Please enter a size (or 'Free').", ok=False)
        else:
            return data
        return None

    def addProduct(self):
        d=self.readForm()
        if d is None:
            return
        try:
            with db.transaction() as tx:
                existing=tx.fetchOne("SELECT ProductID FROM PRODUCT WHERE ProductName = ?", (d["name"],))
                if existing:
                    productId=existing["ProductID"]
                    note=f"Size {d['size']} added to the existing product '{d['name']}'."
                else:
                    productId=tx.insert(
                        "INSERT INTO PRODUCT (CategoryID, ProductName, Description, Price, IsActive) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (d["category_id"], d["name"], d["description"], d["price"], d["active"]))
                    note=f"Product '{d['name']}' added."
                variantId=tx.insert(
                    "INSERT INTO PRODUCT_VARIANT (ProductID, Size, StockQuantity) VALUES (?, ?, ?)",
                    (productId, d["size"], d["stock"]))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.loadRows(selectVariantId=variantId)
        theme.setMessage(self.message, note, ok=True)

    def updateProduct(self):
        r=self.selectedRow()
        d=self.readForm()
        if r is None or d is None:
            return
        try:
            with db.transaction() as tx:
                tx.execute("UPDATE PRODUCT SET CategoryID = ?, ProductName = ?, Description = ?, "
                           "Price = ?, IsActive = ? WHERE ProductID = ?",
                           (d["category_id"], d["name"], d["description"], d["price"], d["active"],
                            r["ProductID"]))
                tx.execute("UPDATE PRODUCT_VARIANT SET Size = ?, StockQuantity = ? WHERE VariantID = ?",
                           (d["size"], d["stock"], r["VariantID"]))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.loadRows(selectVariantId=r["VariantID"])
        theme.setMessage(self.message, f"'{d['name']}' updated.", ok=True)

    def deleteProduct(self):
        r=self.selectedRow()
        if r is None:
            return
        if not theme.askYesNo(self, f"Deactivate '{r['ProductName']}'?\n\n"
                                      "It will be hidden from customers, but kept in the database "
                                      "so past orders keep their history."):
            return
        try:
            db.execute("UPDATE PRODUCT SET IsActive = 0 WHERE ProductID = ?", (r["ProductID"],))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.loadRows(selectVariantId=r["VariantID"])
        theme.setMessage(self.message, f"'{r['ProductName']}' deactivated.", ok=True)

    def openCategories(self):
        CategoryDialog(self).exec()
        self.loadCategories()
        self.loadRows()
