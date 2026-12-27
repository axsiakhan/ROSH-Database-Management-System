from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                             QListWidgetItem, QPushButton, QVBoxLayout, QWidget)

import db
import pdf_export
import theme


class StatusStepper(QWidget):
    
    STEPS=["Pending", "Processing", "Shipped", "Delivered"]

    def __init__(self):
        super().__init__()
        self.status="Pending"
        self.setMinimumHeight(74)

    def setStatus(self, status):
        self.status=status
        self.update()                     

    def paintEvent(self, event):
        p=QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        reached=self.STEPS.index(self.status) if self.status in self.STEPS else -1
        count=len(self.STEPS)
        margin=70
        stepWidth=(self.width() - 2 * margin) / (count - 1)
        y=22

        for i in range(count - 1):
            colour=QColor(theme.GOLD) if i < reached else QColor("#E3DCCB")
            pen=QPen(colour)
            pen.setWidth(4)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            p.setPen(pen)
            p.drawLine(int(margin + i * stepWidth), y, int(margin + (i + 1) * stepWidth), y)

        labelFont=QFont(self.font())
        labelFont.setPixelSize(12)
        for i, name in enumerate(self.STEPS):
            x=margin + i * stepWidth
            done=i <= reached
            p.setPen(QPen(QColor(theme.GOLD if done else "#D8CFBA"), 2))
            p.setBrush(QColor(theme.GOLD if done else "white"))
            p.drawEllipse(QRectF(x - 13, y - 13, 26, 26))
            if done:                                    
                p.setPen(QPen(QColor(theme.INK), 2.4, Qt.PenStyle.SolidLine,
                              Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
                p.drawLine(int(x - 5), y, int(x - 1), y + 4)
                p.drawLine(int(x - 1), y + 4, int(x + 6), y - 4)
            labelFont.setBold(i == reached)
            p.setFont(labelFont)
            p.setPen(QColor(theme.INK if done else theme.MUTED))
            p.drawText(QRectF(x - 60, y + 20, 120, 20), Qt.AlignmentFlag.AlignCenter, name)


class TrackingPage(QWidget):
    returnRequested=pyqtSignal(int)    

    def __init__(self, user):
        super().__init__()
        self.setObjectName("page")
        self.user=user
        self.currentOrderId=None

        layout=QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Order Tracking", "Follow your order from our studio to your door."))

        body=QHBoxLayout()
        body.setSpacing(16)

        left=theme.Card(padding=16, spacing=8)
        title=QLabel("My orders")
        title.setObjectName("section")
        left.body.addWidget(title)
        self.orderList=QListWidget()
        self.orderList.setStyleSheet(
            "QListWidget { border: none; background: transparent; outline: 0; }"
            "QListWidget::item { padding: 11px 10px; border-radius: 9px; }"
            "QListWidget::item:selected { background: #F7E7B5; color: #111; }"
            "QListWidget::item:hover { background: #FBF3DA; }")
        left.body.addWidget(self.orderList, 1)
        left.setFixedWidth(270)
        body.addWidget(left)

        right=QVBoxLayout()
        right.setSpacing(14)

        searchCard=theme.Card(padding=14)
        searchRow=QHBoxLayout()
        searchRow.setSpacing(10)
        idLabel=QLabel("Order ID")
        idLabel.setObjectName("fieldLabel")
        self.orderInput=QLineEdit()
        self.orderInput.setPlaceholderText("e.g. 1001")
        self.trackButton=QPushButton("Track")
        self.trackButton.setObjectName("dark")
        searchRow.addWidget(idLabel)
        searchRow.addWidget(self.orderInput, 1)
        searchRow.addWidget(self.trackButton)
        searchCard.body.addLayout(searchRow)
        right.addWidget(searchCard)

        self.message=QLabel("")
        right.addWidget(self.message)

        self.details=theme.Card(padding=22, spacing=14)
        head=QHBoxLayout()
        self.orderTitle=QLabel("")
        self.orderTitle.setObjectName("title")
        self.statusPill=QLabel("")
        head.addWidget(self.orderTitle)
        head.addSpacing(14)
        head.addWidget(self.statusPill, alignment=Qt.AlignmentFlag.AlignVCenter)
        head.addStretch()
        self.details.body.addLayout(head)

        self.stepper=StatusStepper()
        self.details.body.addWidget(self.stepper)

        facts=QGridLayout()
        facts.setHorizontalSpacing(30)
        self.dateValue=QLabel("")
        self.paymentValue=QLabel("")
        self.addressValue=QLabel("")
        self.addressValue.setWordWrap(True)
        for col, (name, widget) in enumerate([("ORDER DATE", self.dateValue),
                                              ("PAYMENT", self.paymentValue),
                                              ("DELIVERED TO", self.addressValue)]):
            facts.addWidget(theme.fieldLabel(name), 0, col)
            widget.setStyleSheet("font-weight: 600; font-size: 14px;")
            facts.addWidget(widget, 1, col)
        facts.setColumnStretch(2, 1)
        self.details.body.addLayout(facts)

        self.itemsTable=theme.makeTable(["Product", "Size", "Qty", "Price"],
                                            stretchColumn=0, rowHeight=40)
        self.details.body.addWidget(self.itemsTable, 1)

        foot=QHBoxLayout()
        self.returnButton=QPushButton("Request a return")
        self.returnButton.hide()
        self.invoiceButton=QPushButton("Download Invoice")
        self.invoiceButton.setObjectName("dark")
        self.totalLabel=QLabel("")
        self.totalLabel.setObjectName("total")
        foot.addWidget(self.invoiceButton)
        foot.addWidget(self.returnButton)
        foot.addStretch()
        foot.addWidget(self.totalLabel)
        self.details.body.addLayout(foot)
        right.addWidget(self.details, 1)
        self.details.hide()                      

        body.addLayout(right, 1)
        layout.addLayout(body, 1)

        self.trackButton.clicked.connect(self.trackClicked)
        self.orderInput.returnPressed.connect(self.trackClicked)
        self.orderList.itemClicked.connect(self.listClicked)
        self.returnButton.clicked.connect(lambda: self.returnRequested.emit(self.currentOrderId))
        self.invoiceButton.clicked.connect(self.downloadInvoice)

    def refresh(self):
        
        try:
            orders=db.fetchAll("SELECT OrderID, OrderDate, Status FROM ORDERS "
                                  "WHERE CustomerID = ? ORDER BY OrderDate DESC", (self.user["id"],))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        self.orderList.clear()
        for order in orders:
            item=QListWidgetItem(f"#{order['OrderID']}   ·   {theme.dateText(order['OrderDate'])}"
                                   f"\n{order['Status']}")
            item.setData(Qt.ItemDataRole.UserRole, order["OrderID"])
            self.orderList.addItem(item)
        if self.currentOrderId:
            self.showOrder(self.currentOrderId)

    def listClicked(self, item):
        self.showOrder(item.data(Qt.ItemDataRole.UserRole))

    def trackClicked(self):
        text=self.orderInput.text().strip().lstrip("#")
        if not text.isdigit():
            self.details.hide()
            theme.setMessage(self.message, "Please type the order number, e.g. 1001.", ok=False)
            return
        self.showOrder(int(text))

    def showOrder(self, orderId):
        self.orderInput.setText(str(orderId))
        try:
            order=db.fetchOne(
                "SELECT o.OrderID, o.OrderDate, o.Status, o.TotalAmount, "
                "       p.Method, p.PaymentStatus, a.Street, a.City, a.PostalCode "
                "FROM ORDERS o "
                "JOIN PAYMENT p ON p.OrderID = o.OrderID "
                "JOIN ADDRESS a ON a.AddressID = o.AddressID "
                "WHERE o.OrderID = ? AND o.CustomerID = ?", (orderId, self.user["id"]))
            if order is None:
                self.currentOrderId=None
                self.details.hide()
                theme.setMessage(self.message, f"No order #{orderId} was found on your account.", ok=False)
                return
            items=db.fetchAll(
                "SELECT oi.Quantity, oi.UnitPrice, v.Size, p.ProductName "
                "FROM ORDER_ITEM oi "
                "JOIN PRODUCT_VARIANT v ON v.VariantID = oi.VariantID "
                "JOIN PRODUCT p ON p.ProductID = v.ProductID "
                "WHERE oi.OrderID = ? ORDER BY oi.OrderItemID", (orderId,))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        self.message.clear()
        self.currentOrderId=orderId
        self.orderTitle.setText(f"Order #{order['OrderID']}")
        theme.stylePill(self.statusPill, order["Status"])
        self.stepper.setStatus(order["Status"])
        self.stepper.setVisible(order["Status"] != "Cancelled")
        self.dateValue.setText(theme.dateText(order["OrderDate"]))
        self.paymentValue.setText(f"{order['Method']}  -  {order['PaymentStatus']}")
        self.addressValue.setText(f"{order['Street']}, {order['City']} {order['PostalCode']}")

        self.itemsTable.setRowCount(len(items))
        for row, item in enumerate(items):
            self.itemsTable.setItem(row, 0, theme.tableItem(item["ProductName"], bold=True))
            self.itemsTable.setItem(row, 1, theme.tableItem(theme.sizeText(item["Size"])))
            self.itemsTable.setItem(row, 2, theme.tableItem(item["Quantity"]))
            self.itemsTable.setItem(row, 3, theme.tableItem(
                theme.money(item["UnitPrice"] * item["Quantity"]), align="right"))
        self.totalLabel.setText("Total: " + theme.money(order["TotalAmount"]))
        self.returnButton.setVisible(order["Status"] == "Delivered")
        self.details.show()

    def downloadInvoice(self):
        if not self.currentOrderId:
            return
        try:
            path=pdf_export.downloadInvoice(self, self.currentOrderId, self.user["id"])
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        if path:
            theme.setMessage(self.message, f"Invoice saved to {path}", ok=True)
