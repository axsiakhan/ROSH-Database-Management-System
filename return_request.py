from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QCheckBox, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                             QSpinBox, QVBoxLayout, QWidget)

import db
import theme

QUICK_REASONS=["Size too small", "Size too large", "Colour looks different",
                 "Damaged item", "Changed my mind"]


class ReturnRequestPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.setObjectName("page")
        self.user=user
        self.orderId=None
        self.rows=[]             

        layout=QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Return Request",
                                          "Not quite right? Tell us which items to take back."))

        form=theme.Card(padding=20, spacing=8)
        row1=QHBoxLayout()
        row1.setSpacing(10)
        self.orderInput=QLineEdit()
        self.orderInput.setPlaceholderText("Order ID, e.g. 1001")
        self.orderInput.setMaximumWidth(260)
        self.loadButton=QPushButton("Load order")
        self.loadButton.setObjectName("dark")
        self.orderNote=QLabel("")
        self.orderNote.setObjectName("muted")
        row1.addWidget(self.orderInput)
        row1.addWidget(self.loadButton)
        row1.addSpacing(10)
        row1.addWidget(self.orderNote, 1)
        form.body.addWidget(theme.fieldLabel("Order ID"))
        form.body.addLayout(row1)

        form.body.addSpacing(6)
        form.body.addWidget(theme.fieldLabel("Reason"))
        self.reason=QLineEdit()
        self.reason.setPlaceholderText("Tell us why you are returning these items")
        form.body.addWidget(self.reason)
        chips=QHBoxLayout()
        chips.setSpacing(8)
        for text in QUICK_REASONS:            
            chip=QPushButton(text)
            chip.setObjectName("chip")
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.clicked.connect(lambda _checked, t=text: self.reason.setText(t))
            chips.addWidget(chip)
        chips.addStretch()
        form.body.addLayout(chips)
        layout.addWidget(form)

        tableCard=theme.Card(padding=18)
        self.table=theme.makeTable(["Return?", "Product", "Size", "Ordered", "Can return", "Return qty"],stretchColumn=1, rowHeight=52)
        tableCard.body.addWidget(self.table)
        layout.addWidget(tableCard, 1)

        bottom=QHBoxLayout()
        self.message=QLabel("")
        self.submitButton=QPushButton("Submit Request")
        self.submitButton.setObjectName("primary")
        self.submitButton.setMinimumHeight(44)
        self.submitButton.setMinimumWidth(170)
        self.submitButton.setEnabled(False)
        bottom.addWidget(self.message, 1)
        bottom.addWidget(self.submitButton)
        layout.addLayout(bottom)

        self.loadButton.clicked.connect(self.loadClicked)
        self.orderInput.returnPressed.connect(self.loadClicked)
        self.submitButton.clicked.connect(self.submit)

    def refresh(self):
        if self.orderId:
            self.loadOrder(self.orderId, keepMessage=True)

    def loadClicked(self):
        text=self.orderInput.text().strip().lstrip("#")
        if not text.isdigit():
            theme.setMessage(self.message, "Please type the order number, e.g. 1001.", ok=False)
            return
        self.loadOrder(int(text))

    def clearTable(self):
        self.table.setRowCount(0)
        self.rows=[]
        self.submitButton.setEnabled(False)

    def loadOrder(self, orderId, keepMessage=False):
        self.orderInput.setText(str(orderId))
        if not keepMessage:
            self.message.clear()
        self.orderNote.clear()
        try:
            order=db.fetchOne("SELECT OrderID, Status FROM ORDERS "
                                 "WHERE OrderID = ? AND CustomerID = ?", (orderId, self.user["id"]))
            if order is None:
                self.orderId=None
                self.clearTable()
                theme.setMessage(self.message, f"No order #{orderId} was found on your account.", ok=False)
                return
            if order["Status"] != "Delivered":           
                self.orderId=None
                self.clearTable()
                theme.setMessage(self.message,
                                  f"Order #{orderId} is {order['Status']}. "
                                  "Only delivered orders can be returned.", ok=False)
                return
            items=db.fetchAll(
                "SELECT oi.OrderItemID, oi.Quantity, p.ProductName, v.Size, "
                "  COALESCE((SELECT SUM(ri.Quantity) FROM RETURN_ITEM ri "
                "            JOIN RETURN_REQUEST rr ON rr.ReturnID = ri.ReturnID "
                "            WHERE ri.OrderItemID = oi.OrderItemID AND rr.Status <> 'Rejected'), 0) "
                "  AS AlreadyReturned "
                "FROM ORDER_ITEM oi "
                "JOIN PRODUCT_VARIANT v ON v.VariantID = oi.VariantID "
                "JOIN PRODUCT p ON p.ProductID = v.ProductID "
                "WHERE oi.OrderID = ? ORDER BY oi.OrderItemID", (orderId,))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        self.orderId=orderId
        self.orderNote.setText(f"Order #{orderId} is Delivered - tick the items you want to return.")
        self.rows=[]
        self.table.setRowCount(len(items))
        anyAvailable=False
        for r, item in enumerate(items):
            available=item["Quantity"] - item["AlreadyReturned"]
            anyAvailable=anyAvailable or available > 0

            checkbox=QCheckBox()
            checkbox.setEnabled(available > 0)
            spin=QSpinBox()
            spin.setMinimum(1)
            spin.setMaximum(max(1, available))
            spin.setEnabled(False)
            checkbox.toggled.connect(spin.setEnabled)     

            holder=QWidget()                          
            holderLayout=QHBoxLayout(holder)
            holderLayout.setContentsMargins(0, 0, 0, 0)
            holderLayout.addStretch()
            holderLayout.addWidget(checkbox)
            holderLayout.addStretch()
            self.table.setCellWidget(r, 0, holder)

            self.table.setItem(r, 1, theme.tableItem(item["ProductName"], bold=True))
            self.table.setItem(r, 2, theme.tableItem(theme.sizeText(item["Size"])))
            self.table.setItem(r, 3, theme.tableItem(item["Quantity"]))
            note=str(available) if available > 0 else "already requested"
            self.table.setItem(r, 4, theme.tableItem(note))
            self.table.setCellWidget(r, 5, spin)
            self.rows.append({"order_item_id": item["OrderItemID"], "checkbox": checkbox,
                              "spin": spin, "name": item["ProductName"], "available": available})
        self.submitButton.setEnabled(anyAvailable)
        if not anyAvailable:
            theme.setMessage(self.message, "Every item of this order already has a return request.", ok=False)

    def submit(self):
        reason=self.reason.text().strip()
        chosen=[r for r in self.rows if r["checkbox"].isChecked()]
        if not chosen:
            theme.setMessage(self.message, "Please tick at least one item to return.", ok=False)
            return
        if not reason:
            theme.setMessage(self.message, "Please tell us the reason for the return.", ok=False)
            return
        for r in chosen:                                  
            if r["spin"].value() > r["available"]:
                theme.setMessage(self.message, f"You can return at most {r['available']} of {r['name']}.",
                                  ok=False)
                return
        items=",".join(f"{r['order_item_id']}:{r['spin'].value()}" for r in chosen)
        try:
            row=db.fetchOne(
                "SET NOCOUNT ON; "
                "DECLARE @NewReturnID INT; "
                "EXEC dbo.sp_SubmitReturn @OrderID = ?, @CustomerID = ?, @Reason = ?, @Items = ?, "
                "     @ReturnID = @NewReturnID OUTPUT; "
                "SELECT @NewReturnID AS ReturnID;",
                (self.orderId, self.user["id"], reason, items))
            returnId=row["ReturnID"]
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        self.reason.clear()
        self.loadOrder(self.orderId, keepMessage=True)      
        theme.setMessage(self.message, f"Return #{returnId} submitted - status: Requested.", ok=True)
