from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSplitter,
                             QVBoxLayout, QWidget)

import db
import pdf_export
import theme

next_status={"Pending":"Processing","Processing":"Shipped","Shipped":"Delivered"}
can_cancel=["Pending","Processing"]
statuses=["Pending","Processing","Shipped","Delivered","Cancelled"]


class OrderManagementPage(QWidget):
    def __init__(self,admin):
        super().__init__()
        self.setObjectName("page")
        self.admin=admin
        self.orders=[]

        layout=QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Order Management", "Process orders from Pending to Delivered."))


        stats=QHBoxLayout()
        stats.setSpacing(12)
        self.statNumbers={}
        for status in statuses:
            box=QFrame()
            box.setObjectName("stat")
            boxLayout=QVBoxLayout(box)
            boxLayout.setContentsMargins(16, 10, 16, 10)
            boxLayout.setSpacing(0)
            number=QLabel("0")
            number.setObjectName("statNumber")
            name=QLabel(status.upper())
            name.setObjectName("statLabel")
            boxLayout.addWidget(number)
            boxLayout.addWidget(name)
            stats.addWidget(box)
            self.statNumbers[status]=number
        layout.addLayout(stats)

        card=theme.Card(padding=16, spacing=10)
        filterRow=QHBoxLayout()
        filterRow.setSpacing(10)
        self.search=QLineEdit()
        self.search.setPlaceholderText("Search by order no. (e.g. 1005), customer name, email or phone ...")
        self.search.setClearButtonEnabled(True)
        self.searchButton=QPushButton("Search")
        self.searchButton.setObjectName("dark")
        filterRow.addWidget(self.search, 1)
        filterRow.addWidget(self.searchButton)
        filterRow.addSpacing(10)
        filterLabel=QLabel("Show:")
        filterLabel.setObjectName("muted")
        self.filterBox=QComboBox()
        self.filterBox.addItem("All orders")
        self.filterBox.addItems(statuses)
        self.filterBox.setMinimumWidth(170)
        filterRow.addWidget(filterLabel)
        filterRow.addWidget(self.filterBox)
        card.body.addLayout(filterRow)
        self.resultLabel=QLabel("")
        self.resultLabel.setObjectName("muted")
        card.body.addWidget(self.resultLabel)

        self.table=theme.makeTable(["Order ID", "Customer", "Order date", "Total",
                                       "Payment", "Status", "Handled by"], stretchColumn=1)
        splitter=QSplitter(Qt.Orientation.Vertical)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(14)
        splitter.addWidget(self.table)

        detail=QWidget()
        detailLayout=QVBoxLayout(detail)
        detailLayout.setContentsMargins(0, 4, 0, 0)
        detailLayout.setSpacing(6)

        headRow=QHBoxLayout()
        headRow.setSpacing(8)
        self.detailTitle=QLabel("Order items")
        self.detailTitle.setObjectName("section")
        self.detailTitle.setMinimumWidth(175)
        self.statusBox=QComboBox()
        self.statusBox.setMinimumWidth(140)
        self.statusBox.setToolTip("Next status for this order")
        self.updateButton=QPushButton("Update Status")
        self.updateButton.setObjectName("primary")
        self.cancelButton=QPushButton("Cancel Order")
        self.cancelButton.setObjectName("danger")
        self.invoiceButton=QPushButton("Invoice PDF")
        self.invoiceButton.setToolTip("Download the invoice of this order as a PDF")
        headRow.addWidget(self.detailTitle)
        headRow.addStretch()
        headRow.addWidget(self.statusBox)
        headRow.addWidget(self.updateButton)
        headRow.addWidget(self.cancelButton)
        headRow.addWidget(self.invoiceButton)
        detailLayout.addLayout(headRow)
        for widget in (self.updateButton, self.cancelButton, self.invoiceButton):
            widget.setMinimumWidth(widget.sizeHint().width())

        self.detailInfo=QLabel("Select an order above to see its items.")
        self.detailInfo.setObjectName("muted")
        self.detailInfo.setWordWrap(True)
        detailLayout.addWidget(self.detailInfo)
        self.itemsTable=theme.makeTable(["#", "Product", "Category", "Size", "Qty", "Unit price",
                                         "Line total"], stretchColumn=1, rowHeight=34)
        self.itemsTable.setSelectionMode(self.itemsTable.SelectionMode.NoSelection)
        detailLayout.addWidget(self.itemsTable, 1)
        self.message=QLabel("")
        self.message.hide()
        detailLayout.addWidget(self.message)
        splitter.addWidget(detail)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        card.body.addWidget(splitter, 1)
        layout.addWidget(card, 1)

        self.filterBox.currentIndexChanged.connect(lambda *_: self.loadOrders())
        self.searchButton.clicked.connect(lambda: self.loadOrders())
        self.search.returnPressed.connect(lambda: self.loadOrders())
        self.search.textChanged.connect(lambda text: self.loadOrders() if not text.strip() else None)
        self.table.itemSelectionChanged.connect(self.onSelect)
        self.updateButton.clicked.connect(self.updateStatus)
        self.cancelButton.clicked.connect(self.cancelOrder)
        self.invoiceButton.clicked.connect(self.downloadInvoice)
        self.onSelect()

    def say(self, text, ok=True):
        theme.setMessage(self.message, text, ok=ok)
        self.message.setVisible(bool(text))

    def refresh(self):
        self.message.clear()
        self.message.hide()
        self.loadOrders()

    def loadOrders(self, keepOrderId=None):
        text=self.search.text().strip()
        status=self.filterBox.currentText()
        sql="EXEC dbo.sp_SearchOrders @Search = ?, @Status = ?"
        params=[text, None if status == "All orders" else status]
        try:
            self.orders=db.fetchAll(sql, tuple(params))
            counts=db.fetchAll("SELECT Status, COUNT(*) AS N FROM ORDERS GROUP BY Status")
        except Exception as error:
            self.say(db.friendlyError(error), ok=False)
            return
        countOf={row["Status"]: row["N"] for row in counts}
        for s in statuses:
            self.statNumbers[s].setText(str(countOf.get(s, 0)))
        if text.lstrip("#") or status != "All orders":
            self.resultLabel.setText(f"{len(self.orders)} order(s) found" if self.orders
                                     else "No orders match your search.")
        else:
            self.resultLabel.setText("")
        self.resultLabel.setVisible(bool(self.resultLabel.text()))
        self.fillTable(selectOrderId=keepOrderId)

    def fillTable(self, *_args, selectOrderId=None):
        self.shown=self.orders
        self.table.setRowCount(len(self.shown))
        for r, o in enumerate(self.shown):
            self.table.setItem(r, 0, theme.tableItem(f"#{o['OrderID']}", bold=True))
            self.table.setItem(r, 1, theme.tableItem(o["CustomerName"]))
            self.table.setItem(r, 2, theme.tableItem(theme.dateText(o["OrderDate"])))
            self.table.setItem(r, 3, theme.tableItem(theme.money(o["TotalAmount"]), align="right"))
            payment=f"{o['Method']} · {o['PaymentStatus']}" if o["Method"] else "-"
            self.table.setItem(r, 4, theme.tableItem(payment))
            self.table.setItem(r, 5, theme.statusItem(o["Status"]))
            self.table.setItem(r, 6, theme.tableItem(o["AdminName"] or "-"))
            if o["OrderID"] == selectOrderId:
                self.table.selectRow(r)
        self.onSelect()

    def selectedOrder(self):
        rows=self.table.selectionModel().selectedRows()
        return self.shown[rows[0].row()] if rows else None

    def onSelect(self):
        
        order=self.selectedOrder()
        self.statusBox.clear()
        if order is None:
            self.updateButton.setEnabled(False)
            self.cancelButton.setEnabled(False)
            self.invoiceButton.setEnabled(False)
            self.statusBox.setEnabled(False)
            self.detailTitle.setText("Order items")
            self.detailInfo.setText("Select an order above to see its items.")
            self.itemsTable.setRowCount(0)
            return
        nextStatus=next_status.get(order["Status"])
        if nextStatus:
            self.statusBox.addItem(nextStatus)
        self.statusBox.setEnabled(nextStatus is not None)
        self.updateButton.setEnabled(nextStatus is not None)
        self.cancelButton.setEnabled(order["Status"] in can_cancel)
        self.invoiceButton.setEnabled(True)
        self.showItems(order["OrderID"])

 
    def showItems(self, orderId):
        try:
            header=db.fetchOne(
                "SELECT o.TotalAmount, c.FullName, c.Phone, a.Street, a.City "
                "FROM ORDERS o "
                "JOIN CUSTOMER c ON c.CustomerID = o.CustomerID "
                "JOIN ADDRESS a ON a.AddressID = o.AddressID "
                "WHERE o.OrderID = ?", (orderId,))
            items=db.fetchAll(
                "SELECT oi.OrderItemID, oi.Quantity, oi.UnitPrice, v.Size, p.ProductName, "
                "       cat.CategoryName, oi.Quantity * oi.UnitPrice AS LineTotal "
                "FROM ORDER_ITEM oi "
                "JOIN PRODUCT_VARIANT v ON v.VariantID = oi.VariantID "
                "JOIN PRODUCT p ON p.ProductID = v.ProductID "
                "JOIN CATEGORY cat ON cat.CategoryID = p.CategoryID "
                "WHERE oi.OrderID = ? ORDER BY oi.OrderItemID", (orderId,))
        except Exception as error:
            self.say(db.friendlyError(error), ok=False)
            return
        pieces=sum(i["Quantity"] for i in items)
        self.detailTitle.setText(f"Order #{orderId} items")
        if header:
            self.detailInfo.setText(
                f"{header['FullName']}  ·  {header['Phone']}  ·  Deliver to: {header['Street']}, "
                f"{header['City']}  ·  {len(items)} line(s), {pieces} piece(s)  ·  "
                f"Total {theme.money(header['TotalAmount'])}")
        self.itemsTable.setRowCount(len(items))
        for r, i in enumerate(items):
            self.itemsTable.setItem(r, 0, theme.tableItem(r + 1, align="center"))
            self.itemsTable.setItem(r, 1, theme.tableItem(i["ProductName"], bold=True))
            self.itemsTable.setItem(r, 2, theme.tableItem(i["CategoryName"]))
            self.itemsTable.setItem(r, 3, theme.tableItem(theme.sizeText(i["Size"]), align="center"))
            self.itemsTable.setItem(r, 4, theme.tableItem(i["Quantity"], align="center"))
            self.itemsTable.setItem(r, 5, theme.tableItem(theme.money(i["UnitPrice"]), align="right"))
            self.itemsTable.setItem(r, 6, theme.tableItem(theme.money(i["LineTotal"]), align="right",
                                                          bold=True))

    def updateStatus(self):
        order=self.selectedOrder()
        if order is None or self.statusBox.count() == 0:
            return
        newStatus=self.statusBox.currentText()
        try:
            db.execute("EXEC dbo.sp_UpdateOrderStatus @OrderID = ?, @AdminID = ?, "
                       "@OldStatus = ?, @NewStatus = ?",
                       (order["OrderID"], self.admin["id"], order["Status"], newStatus))
        except Exception as error:
            self.say(db.friendlyError(error), ok=False)
            return
        self.loadOrders(keepOrderId=order["OrderID"])
        self.say(f"Order #{order['OrderID']} status updated to {newStatus}.", ok=True)

 
    def cancelOrder(self):
        order=self.selectedOrder()
        if order is None:
            return
        if not theme.askYesNo(self, f"Cancel order #{order['OrderID']}?\n"
                                      "The items will be put back into stock."):
            return
        try:
            db.execute("EXEC dbo.sp_CancelOrder @OrderID = ?, @AdminID = ?, @OldStatus = ?",
                       (order["OrderID"], self.admin["id"], order["Status"]))
        except Exception as error:
            self.say(db.friendlyError(error), ok=False)
            return
        self.loadOrders(keepOrderId=order["OrderID"])
        self.say(
                          f"Order #{order['OrderID']} cancelled - stock restored.", ok=True)

    def downloadInvoice(self):
        order=self.selectedOrder()
        if order is None:
            return
        try:
            path=pdf_export.downloadInvoice(self, order["OrderID"])
        except Exception as error:
            self.say(db.friendlyError(error), ok=False)
            return
        if path:
            self.say(f"Invoice for order #{order['OrderID']} saved to {path}", ok=True)
