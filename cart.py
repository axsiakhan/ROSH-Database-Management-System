from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (QHBoxLayout, QLabel, QPushButton, QSpinBox,
                             QVBoxLayout, QWidget)

import db
import theme


class CartPage(QWidget):
    cartChanged=pyqtSignal()
    checkoutRequested=pyqtSignal()

    def __init__(self, user):
        super().__init__()
        self.setObjectName("page")
        self.user=user
        self.items=[]                      

        layout=QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Shopping Cart", "Review your pieces before checkout."))

        card=theme.Card(padding=18)
        self.table=theme.makeTable(["Product","Size","Qty","Unit price","Subtotal"],
                                      stretchColumn=0, rowHeight=68)
        self.table.setIconSize(QSize(52, 52))
        card.body.addWidget(self.table)

      
        controls=QHBoxLayout()
        controls.setSpacing(10)
        self.removeButton=QPushButton("Remove selected")
        self.removeButton.setObjectName("danger")
        qtyLabel=QLabel("Quantity:")
        qtyLabel.setObjectName("muted")
        self.qty=QSpinBox()
        self.qty.setMinimum(1)
        self.updateButton=QPushButton("Update quantity")
        controls.addWidget(self.removeButton)
        controls.addSpacing(18)
        controls.addWidget(qtyLabel)
        controls.addWidget(self.qty)
        controls.addWidget(self.updateButton)
        controls.addStretch()
        card.body.addLayout(controls)
        layout.addWidget(card, 1)

        
        bottom=QHBoxLayout()
        self.message=QLabel("")
        bottom.addWidget(self.message, 1)
        self.totalLabel=QLabel("Total: Rs. 0")
        self.totalLabel.setObjectName("total")
        self.checkoutButton=QPushButton("Checkout")
        self.checkoutButton.setObjectName("primary")
        self.checkoutButton.setMinimumHeight(44)
        self.checkoutButton.setMinimumWidth(160)
        self.checkoutButton.setCursor(Qt.CursorShape.PointingHandCursor)
        bottom.addWidget(self.totalLabel)
        bottom.addSpacing(20)
        bottom.addWidget(self.checkoutButton)
        layout.addLayout(bottom)

        self.table.itemSelectionChanged.connect(self.onRowSelected)
        self.removeButton.clicked.connect(self.removeSelected)
        self.updateButton.clicked.connect(self.updateQuantity)
        self.checkoutButton.clicked.connect(self.checkoutRequested.emit)

 
    def refresh(self):
        self.message.clear()
        self.loadCart()


    def loadCart(self):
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
            nameCell=theme.tableItem(item["ProductName"], bold=True)
            nameCell.setIcon(QIcon(theme.productPixmap(item["ProductID"], item["ProductName"],
                                                         item["CategoryName"], 52, 52)))
            self.table.setItem(row, 0, nameCell)
            self.table.setItem(row, 1, theme.tableItem(theme.sizeText(item["Size"])))
            self.table.setItem(row, 2, theme.tableItem(item["Quantity"]))
            self.table.setItem(row, 3, theme.tableItem(theme.money(item["Price"]), align="right"))
            self.table.setItem(row, 4, theme.tableItem(theme.money(subtotal), align="right", bold=True))

        self.totalLabel.setText("Total: " + theme.money(total))
        hasItems=len(self.items) > 0
        self.checkoutButton.setEnabled(hasItems)
        self.removeButton.setEnabled(False)
        self.updateButton.setEnabled(False)
        self.qty.setEnabled(False)
        if not hasItems:
            theme.setMessage(self.message, "Your cart is empty - add something from Browse Products.",
                              ok=True)
            self.message.setStyleSheet("color: #7A7264; font-weight: 600;")

    
    def selectedItem(self):
        rows=self.table.selectionModel().selectedRows()
        return self.items[rows[0].row()] if rows else None

    
    def onRowSelected(self):
        item=self.selectedItem()
        enabled=item is not None
        self.removeButton.setEnabled(enabled)
        self.updateButton.setEnabled(enabled)
        self.qty.setEnabled(enabled)
        if item:
            limit=max(1, item["StockQuantity"])
            self.qty.setMaximum(limit)
            self.qty.setValue(min(item["Quantity"], limit))

    
    def removeSelected(self):
        item=self.selectedItem()
        if not item:
            return
        try:
            cartId=db.getCartId(self.user["id"])
            db.execute("DELETE FROM CART_ITEM WHERE CartID = ? AND VariantID = ?",
                       (cartId, item["VariantID"]))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.loadCart()
        theme.setMessage(self.message, f"Removed {item['ProductName']} from your cart.", ok=True)
        self.cartChanged.emit()

    def updateQuantity(self):
        item=self.selectedItem()
        if not item:
            return
        newQty=self.qty.value()
        if newQty > item["StockQuantity"]:                 
            theme.setMessage(self.message, f"Only {item['StockQuantity']} in stock.", ok=False)
            return
        try:
            cartId=db.getCartId(self.user["id"])
            db.execute("UPDATE CART_ITEM SET Quantity = ? WHERE CartID = ? AND VariantID = ?",
                       (newQty, cartId, item["VariantID"]))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.loadCart()
        theme.setMessage(self.message, "Quantity updated - total recalculated.", ok=True)
        self.cartChanged.emit()
