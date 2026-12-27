from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (QButtonGroup, QComboBox, QDialog, QFormLayout,QHBoxLayout, QLabel, QLineEdit, QPushButton, QRadioButton,QVBoxLayout, QWidget)

import db
import theme

provinces=["Sindh","Punjab","Khyber Pakhtunkhwa","Balochistan","Islamabad Capital Territory","Gilgit-Baltistan", "Azad Kashmir"]


class AddressDialog(QDialog):

    def __init__(self, parent, customerId):
        super().__init__(parent)
        self.customerId=customerId
        self.setWindowTitle("New delivery address")
        self.setMinimumWidth(440)

        layout=QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(8)
        title=QLabel("New delivery address")
        title.setObjectName("section")
        layout.addWidget(title)

        self.street=QLineEdit()
        self.street.setPlaceholderText("House 12, Block 5, Clifton")
        self.city=QLineEdit()
        self.city.setPlaceholderText("Karachi")
        self.province=QComboBox()
        self.province.addItems(provinces)
        self.postal=QLineEdit()
        self.postal.setPlaceholderText("75600")
        for text, widget in [("Street / house", self.street), ("City", self.city),
                             ("Province", self.province), ("Postal code", self.postal)]:
            layout.addWidget(theme.fieldLabel(text))
            layout.addWidget(widget)

        self.message=QLabel("")
        layout.addWidget(self.message)
        buttons=QHBoxLayout()
        buttons.addStretch()
        cancel=QPushButton("Cancel")
        save=QPushButton("Save address")
        save.setObjectName("primary")
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

        cancel.clicked.connect(self.reject)
        save.clicked.connect(self.save)

    def save(self):
        street=self.street.text().strip()
        city=self.city.text().strip()
        postal=self.postal.text().strip()
        if not street or not city or not postal:
            theme.setMessage(self.message, "Please fill in street, city and postal code.", ok=False)
            return
        try:
            with db.transaction() as tx:
                tx.insert("INSERT INTO ADDRESS (CustomerID, Street, City, Province, PostalCode, IsDefault) "
                          "VALUES (?, ?, ?, ?, ?, ?)",
                          (self.customerId, street, city, self.province.currentText(), postal,
                           0))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.accept()


class CheckoutPage(QWidget):
    orderPlaced=pyqtSignal(int)         
    trackRequested=pyqtSignal(int)     

    def __init__(self, user):
        super().__init__()
        self.setObjectName("page")
        self.user=user
        self.items=[]
        self.lastOrderId=None

        layout=QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Order Processing","Choose where to deliver and how you would like to pay."))

        body=QHBoxLayout()
        body.setSpacing(16)

        left=theme.Card(padding=20, spacing=8)
        self.orderId=QLineEdit("Assigned when you place the order")
        self.orderId.setReadOnly(True)
        self.customer=QLineEdit(user["name"])
        self.customer.setReadOnly(True)
        left.body.addWidget(theme.fieldLabel("Order ID"))
        left.body.addWidget(self.orderId)
        left.body.addWidget(theme.fieldLabel("Customer"))
        left.body.addWidget(self.customer)

        left.body.addWidget(theme.fieldLabel("Delivery address"))
        addressRow=QHBoxLayout()
        self.addressBox=QComboBox()
        self.addAddressButton=QPushButton("+ New")
        addressRow.addWidget(self.addressBox, 1)
        addressRow.addWidget(self.addAddressButton)
        left.body.addLayout(addressRow)

        left.body.addSpacing(6)
        left.body.addWidget(theme.fieldLabel("Payment method"))
        self.codRadio=QRadioButton("Cash on Delivery")
        self.onlineRadio=QRadioButton("Online payment")
        self.codRadio.setChecked(True)
        group=QButtonGroup(self)
        group.addButton(self.codRadio)
        group.addButton(self.onlineRadio)
        left.body.addWidget(self.codRadio)
        left.body.addWidget(self.onlineRadio)
        left.body.addStretch()
        left.setFixedWidth(360)
        body.addWidget(left)

        right=theme.Card(padding=18)
        self.table=theme.makeTable(["Product", "Size", "Qty", "Unit price", "Subtotal"],stretchColumn=0, rowHeight=60)
        self.table.setIconSize(QSize(46, 46))
        right.body.addWidget(self.table, 1)

        totalRow=QHBoxLayout()
        totalName=QLabel("Total amount")
        totalName.setObjectName("muted")
        self.totalLabel=QLabel("Rs. 0")
        self.totalLabel.setObjectName("total")
        totalRow.addStretch()
        totalRow.addWidget(totalName)
        totalRow.addSpacing(12)
        totalRow.addWidget(self.totalLabel)
        right.body.addLayout(totalRow)
        body.addWidget(right, 1)
        layout.addLayout(body, 1)

        bottom=QHBoxLayout()
        self.message=QLabel("")
        self.trackButton=QPushButton("Track this order  >")
        self.trackButton.setObjectName("link")
        self.trackButton.hide()
        self.placeButton=QPushButton("Place Order")
        self.placeButton.setObjectName("primary")
        self.placeButton.setMinimumHeight(44)
        self.placeButton.setMinimumWidth(170)
        self.placeButton.setCursor(Qt.CursorShape.PointingHandCursor)
        bottom.addWidget(self.message, 1)
        bottom.addWidget(self.trackButton)
        bottom.addSpacing(14)
        bottom.addWidget(self.placeButton)
        layout.addLayout(bottom)

        self.addAddressButton.clicked.connect(self.addAddress)
        self.placeButton.clicked.connect(self.placeOrder)
        self.trackButton.clicked.connect(lambda: self.trackRequested.emit(self.lastOrderId))

    def refresh(self, keepMessage=False):
        if not keepMessage:
            self.message.clear()
            self.trackButton.hide()
            self.orderId.setText("Assigned when you place the order")
        self.loadAddresses()
        self.loadItems()

    def loadAddresses(self):
        current=self.addressBox.currentData()
        self.addressBox.clear()
        rows=db.fetchAll("SELECT AddressID, Street, City, IsDefault FROM ADDRESS "
                            "WHERE CustomerID = ? ORDER BY IsDefault DESC, AddressID",
                            (self.user["id"],))
        for row in rows:
            self.addressBox.addItem(f"{row['Street']}, {row['City']}", row["AddressID"])
        index=self.addressBox.findData(current)
        if index >= 0:
            self.addressBox.setCurrentIndex(index)

    def loadItems(self):
        try:
            self.items=db.fetchAll(db.CART_ITEMS_SQL, (self.user["id"],))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.table.setRowCount(len(self.items))
        total=0
        for row, item in enumerate(self.items):
            subtotal=item["Price"] * item["Quantity"]
            total+=subtotal
            cell=theme.tableItem(item["ProductName"], bold=True)
            cell.setIcon(QIcon(theme.productPixmap(item["ProductID"], item["ProductName"],item["CategoryName"], 46, 46)))
            self.table.setItem(row, 0, cell)
            self.table.setItem(row, 1, theme.tableItem(theme.sizeText(item["Size"])))
            self.table.setItem(row, 2, theme.tableItem(item["Quantity"]))
            self.table.setItem(row, 3, theme.tableItem(theme.money(item["Price"]), align="right"))
            self.table.setItem(row, 4, theme.tableItem(theme.money(subtotal), align="right", bold=True))
        self.totalLabel.setText(theme.money(total))
        self.placeButton.setEnabled(len(self.items)>0)

    def addAddress(self):
        dialog=AddressDialog(self, self.user["id"])
        if dialog.exec():
            self.loadAddresses()
            self.addressBox.setCurrentIndex(self.addressBox.count()-1)

    def placeOrder(self):
        addressId=self.addressBox.currentData()
        if addressId is None:
            theme.setMessage(self.message, "Please add a delivery address first (+ New).", ok=False)
            return
        method="Cash on Delivery" if self.codRadio.isChecked() else "Online"
        try:
            row=db.fetchOne(
                "SET NOCOUNT ON; "
                "DECLARE @NewOrderID INT; "
                "EXEC dbo.sp_PlaceOrder @CustomerID = ?, @AddressID = ?, @Method = ?, "
                "     @OrderID = @NewOrderID OUTPUT; "
                "SELECT @NewOrderID AS OrderID;",
                (self.user["id"], addressId, method))
            orderId=row["OrderID"]
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        self.lastOrderId=orderId
        self.refresh(keepMessage=True)
        self.orderId.setText(str(orderId))
        theme.setMessage(self.message,
                          f"Order #{orderId} placed - status: Pending. Stock updated.", ok=True)
        self.trackButton.show()
        self.orderPlaced.emit(orderId)
