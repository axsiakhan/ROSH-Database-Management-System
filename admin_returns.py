from PyQt6.QtWidgets import QComboBox, QHeaderView, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

import db
import theme


class ReturnProcessingPage(QWidget):
    def __init__(self, admin):
        super().__init__()
        self.setObjectName("page")
        self.admin=admin
        self.returns=[]
        self.shown=[]

        layout=QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Return Processing", "Review customer return requests."))

        card=theme.Card(padding=16, spacing=10)
        self.table=theme.makeTable(["Return ID", "Order", "Customer", "Reason", "Items",
                                       "Requested", "Status", "Handled by"],
                                      stretchColumn=4, rowHeight=54)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        card.body.addWidget(self.table, 1)
        layout.addWidget(card, 1)

        actions=theme.Card(padding=16)
        row=QHBoxLayout()
        row.setSpacing(10)
        self.approveButton=QPushButton("Approve")
        self.approveButton.setObjectName("primary")
        self.rejectButton=QPushButton("Reject")
        self.rejectButton.setObjectName("danger")
        hint=QLabel("Approving restocks the items and marks the payment as Refunded.")
        hint.setObjectName("muted")
        row.addWidget(self.approveButton)
        row.addWidget(self.rejectButton)
        row.addSpacing(14)
        row.addWidget(hint)
        row.addStretch()
        actions.body.addLayout(row)
        self.message=QLabel("")
        actions.body.addWidget(self.message)
        layout.addWidget(actions)

        self.table.itemSelectionChanged.connect(self.onSelect)
        self.approveButton.clicked.connect(lambda: self.process("Approved"))
        self.rejectButton.clicked.connect(lambda: self.process("Rejected"))
        self.onSelect()

    def refresh(self):
        self.message.clear()
        self.loadReturns()

    def loadReturns(self):
        try:
            requests=db.fetchAll(
                "SELECT rr.ReturnID, rr.OrderID, rr.Reason, rr.RequestDate, rr.Status, "
                "       c.FullName AS CustomerName, a.FullName AS AdminName "
                "FROM RETURN_REQUEST rr "
                "JOIN CUSTOMER c ON c.CustomerID = rr.CustomerID "
                "LEFT JOIN ADMIN a ON a.AdminID = rr.AdminID")
            items=db.fetchAll(
                "SELECT ri.ReturnID, ri.Quantity, p.ProductName, v.Size "
                "FROM RETURN_ITEM ri "
                "JOIN ORDER_ITEM oi ON oi.OrderItemID = ri.OrderItemID "
                "JOIN PRODUCT_VARIANT v ON v.VariantID = oi.VariantID "
                "JOIN PRODUCT p ON p.ProductID = v.ProductID")
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        textOf={}
        for i in items:
            piece=f"{i['ProductName']} ({theme.sizeText(i['Size'])}) x{i['Quantity']}"
            textOf.setdefault(i["ReturnID"], []).append(piece)
        for r in requests:
            r["ItemsText"]=",  ".join(textOf.get(r["ReturnID"], []))

        requests.sort(key=lambda r: r["ReturnID"], reverse=True)
        requests.sort(key=lambda r: 0 if r["Status"] == "Requested" else 1)
        self.returns=requests
        self.fillTable()

    def fillTable(self, *_args, selectReturnId=None):
        self.shown=list(self.returns)
        self.table.setRowCount(len(self.shown))
        for row, r in enumerate(self.shown):
            self.table.setItem(row, 0, theme.tableItem(f"#{r['ReturnID']}", bold=True))
            self.table.setItem(row, 1, theme.tableItem(f"#{r['OrderID']}"))
            self.table.setItem(row, 2, theme.tableItem(r["CustomerName"]))
            self.table.setItem(row, 3, theme.tableItem(r["Reason"]))
            self.table.setItem(row, 4, theme.tableItem(r["ItemsText"]))
            self.table.setItem(row, 5, theme.tableItem(theme.dateText(r["RequestDate"])))
            self.table.setItem(row, 6, theme.statusItem(r["Status"]))
            self.table.setItem(row, 7, theme.tableItem(r["AdminName"] or "-"))
            if r["ReturnID"] == selectReturnId:
                self.table.selectRow(row)
        self.onSelect()

    def selectedReturn(self):
        rows=self.table.selectionModel().selectedRows()
        return self.shown[rows[0].row()] if rows else None

    def onSelect(self):
        selected=self.selectedReturn()
        waiting=selected is not None and selected["Status"] == "Requested"
        self.approveButton.setEnabled(waiting)
        self.rejectButton.setEnabled(waiting)

    def process(self, decision):
        request=self.selectedReturn()
        if request is None:
            return
        report=[]
        try:
            restocked=db.fetchAll("EXEC dbo.sp_ProcessReturn @ReturnID = ?, @AdminID = ?, @Decision = ?",
                                  (request["ReturnID"], self.admin["id"], decision))
            for item in restocked:
                report.append(f"{item['Quantity']} x {item['ProductName']} "
                              f"({theme.sizeText(item['Size'])}) restocked "
                              f"(stock {item['StockBefore']} -> {item['StockAfter']})")
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        self.loadReturns()
        self.fillTable(selectReturnId=request["ReturnID"])
        if decision == "Approved":
            theme.setMessage(self.message, f"Return #{request['ReturnID']} approved - "
                                            + "; ".join(report) + "; payment marked Refunded.", ok=True)
        else:
            theme.setMessage(self.message, f"Return #{request['ReturnID']} rejected.", ok=True)
