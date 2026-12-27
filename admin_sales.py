from datetime import date, datetime, timedelta

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (QComboBox, QDateEdit, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                             QVBoxLayout, QWidget)

import db
import pdf_export
import theme

PRESETS=["All time", "This month", "Last 30 days", "Last 3 months", "This year", "Custom"]


class SalesReportPage(QWidget):
    def __init__(self, admin):
        super().__init__()
        self.setObjectName("page")
        self.admin=admin
        self.data=None

        outer=QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll=QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content=QWidget()
        content.setObjectName("page")
        scroll.setWidget(content)
        outer.addWidget(scroll)

        layout=QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Sales Report",
                                          "Sales, returns and best sellers for any period - download as PDF."))

        controls=theme.Card(padding=16)
        row=QHBoxLayout()
        row.setSpacing(10)
        self.presetBox=QComboBox()
        self.presetBox.addItems(PRESETS)
        self.presetBox.setMinimumWidth(150)
        self.fromDate=QDateEdit()
        self.toDate=QDateEdit()
        for box in (self.fromDate, self.toDate):
            box.setCalendarPopup(True)
            box.setDisplayFormat("dd MMM yyyy")
            box.setMinimumWidth(150)
        self.generateButton=QPushButton("Generate")
        self.generateButton.setObjectName("dark")
        self.invoicesButton=QPushButton("Download Invoices")
        self.pdfButton=QPushButton("Download Report PDF")
        self.pdfButton.setObjectName("primary")
        self.returnsPdfButton=QPushButton("Download Returns PDF")
        row.addWidget(theme.fieldLabel("Period"))
        row.addWidget(self.presetBox)
        row.addSpacing(6)
        row.addWidget(theme.fieldLabel("From"))
        row.addWidget(self.fromDate)
        row.addWidget(theme.fieldLabel("To"))
        row.addWidget(self.toDate)
        row.addWidget(self.generateButton)
        row.addStretch()
        controls.body.addLayout(row)

        downloads=QHBoxLayout()
        downloads.setSpacing(10)
        self.message=QLabel("")
        downloads.addWidget(self.message, 1)
        downloads.addWidget(self.invoicesButton)
        downloads.addWidget(self.returnsPdfButton)
        downloads.addWidget(self.pdfButton)
        controls.body.addLayout(downloads)
        layout.addWidget(controls)

        for widget in (self.generateButton, self.invoicesButton, self.pdfButton, self.returnsPdfButton,
                       self.presetBox, self.fromDate, self.toDate):
            widget.setMinimumWidth(max(widget.minimumWidth(), widget.sizeHint().width()))

        stats=QHBoxLayout()
        stats.setSpacing(12)
        self.statNumbers={}
        for key, name in (("net", "NET SALES"), ("gross", "GROSS SALES"), ("refunded", "RETURNS"),
                          ("orders", "ORDERS"), ("itemsSold", "ITEMS SOLD"),
                          ("average", "AVG ORDER")):
            box=QFrame()
            box.setObjectName("stat")
            boxLayout=QVBoxLayout(box)
            boxLayout.setContentsMargins(12, 10, 12, 10)
            boxLayout.setSpacing(0)
            number=QLabel("-")
            number.setObjectName("statNumber")
            number.setStyleSheet("font-size: 19px;")
            label=QLabel(name)
            label.setObjectName("statLabel")
            boxLayout.addWidget(number)
            boxLayout.addWidget(label)
            stats.addWidget(box, 1)
            self.statNumbers[key]=number
        layout.addLayout(stats)

        tables=QHBoxLayout()
        tables.setSpacing(14)
        catCard=theme.Card(padding=16, spacing=10)
        title=QLabel("Sales by category")
        title.setObjectName("section")
        catCard.body.addWidget(title)
        self.categoryTable=theme.makeTable(["Category", "Qty", "Revenue", "Share"], stretchColumn=0,
                                           rowHeight=40)
        self.categoryTable.setMinimumHeight(250)
        catCard.body.addWidget(self.categoryTable, 1)
        tables.addWidget(catCard, 2)

        prodCard=theme.Card(padding=16, spacing=10)
        title=QLabel("Top products")
        title.setObjectName("section")
        prodCard.body.addWidget(title)
        self.productTable=theme.makeTable(["#", "Product", "Category", "Qty", "Revenue"],
                                          stretchColumn=1, rowHeight=40)
        self.productTable.setMinimumHeight(250)
        prodCard.body.addWidget(self.productTable, 1)
        tables.addWidget(prodCard, 3)
        layout.addLayout(tables, 1)

        retCard=theme.Card(padding=16, spacing=10)
        title=QLabel("Returns")
        title.setObjectName("section")
        retCard.body.addWidget(title)
        self.returnSummary=QLabel("")
        self.returnSummary.setWordWrap(True)
        retCard.body.addWidget(self.returnSummary)
        self.returnTable=theme.makeTable(["Return", "Date", "Order", "Customer", "Status", "Reason"],
                                         stretchColumn=5, rowHeight=40)
        self.returnTable.setMinimumHeight(300)
        retCard.body.addWidget(self.returnTable, 1)
        layout.addWidget(retCard, 1)

        self.presetBox.currentIndexChanged.connect(self.presetChanged)
        self.fromDate.dateChanged.connect(self.datesEdited)
        self.toDate.dateChanged.connect(self.datesEdited)
        self.generateButton.clicked.connect(self.generate)
        self.pdfButton.clicked.connect(self.downloadReport)
        self.invoicesButton.clicked.connect(self.downloadInvoices)
        self.returnsPdfButton.clicked.connect(self.downloadReturns)
        self.presetChanged()

    def presetChanged(self, *_args):
        preset=self.presetBox.currentText()
        if preset == "Custom":
            return
        today=date.today()
        start={"All time": date(2020, 1, 1),
               "This month": today.replace(day=1),
               "Last 30 days": today - timedelta(days=29),
               "Last 3 months": today - timedelta(days=89),
               "This year": today.replace(month=1, day=1)}[preset]
        self._settingDates=True
        self.fromDate.setDate(QDate(start.year, start.month, start.day))
        self.toDate.setDate(QDate(today.year, today.month, today.day))
        self._settingDates=False
        self.generate()

    def datesEdited(self, *_args):
        if getattr(self, "_settingDates", False):
            return
        self.presetBox.blockSignals(True)
        self.presetBox.setCurrentText("Custom")
        self.presetBox.blockSignals(False)

    def period(self):
        start=self.fromDate.date().toPyDate()
        end=self.toDate.date().toPyDate()
        return (datetime.combine(start, datetime.min.time()),
                datetime.combine(end + timedelta(days=1), datetime.min.time()))

    def refresh(self):
        self.message.clear()
        self.generate()

    def generate(self):
        start, end=self.period()
        if start >= end:
            theme.setMessage(self.message, "The 'From' date must be on or before the 'To' date.", ok=False)
            return
        try:
            self.data=pdf_export.loadSales(start, end)
        except Exception as error:
            self.data=None
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        d=self.data
        self.message.clear()
        self.statNumbers["net"].setText(theme.money(d["net"]))
        self.statNumbers["gross"].setText(theme.money(d["gross"]))
        self.statNumbers["refunded"].setText(theme.money(d["refunded"]))
        self.statNumbers["orders"].setText(str(d["orders"]))
        self.statNumbers["itemsSold"].setText(str(d["itemsSold"]))
        self.statNumbers["average"].setText(theme.money(d["average"]))

        gross=d["gross"] or 1
        self.categoryTable.setRowCount(len(d["categories"]))
        for r, row in enumerate(d["categories"]):
            self.categoryTable.setItem(r, 0, theme.tableItem(row["CategoryName"], bold=True))
            self.categoryTable.setItem(r, 1, theme.tableItem(row["Qty"], align="center"))
            self.categoryTable.setItem(r, 2, theme.tableItem(theme.money(row["Revenue"]), align="right"))
            self.categoryTable.setItem(r, 3, theme.tableItem(
                f"{100 * float(row['Revenue']) / gross:.1f}%", align="right"))

        self.productTable.setRowCount(len(d["products"]))
        for r, row in enumerate(d["products"]):
            self.productTable.setItem(r, 0, theme.tableItem(r + 1, align="center"))
            self.productTable.setItem(r, 1, theme.tableItem(row["ProductName"], bold=True))
            self.productTable.setItem(r, 2, theme.tableItem(row["CategoryName"]))
            self.productTable.setItem(r, 3, theme.tableItem(row["Qty"], align="center"))
            self.productTable.setItem(r, 4, theme.tableItem(theme.money(row["Revenue"]), align="right"))

        try:
            r=pdf_export.loadReturns(start, end)
        except Exception as error:
            self.returnSummary.setText("")
            self.returnTable.setRowCount(0)
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
        else:
            s=r["summary"]

            def pick(*names):
                for name in names:
                    if name in s and s[name] is not None:
                        return s[name]
                return 0

            self.returnSummary.setText(
                f"{pick('allreq', 'TotalRequests')} requests  |  "
                f"{pick('pending', 'Requested')} pending  |  "
                f"{pick('approved', 'Approved')} approved  |  "
                f"{pick('rejected', 'Rejected')} rejected  |  "
                f"{pick('unitsreturn', 'ItemsReturned')} units returned  |  "
                f"refunded {theme.money(pick('refunded', 'RefundedValue'))}  |  "
                f"awaiting {theme.money(pick('pendingval', 'AwaitingValue'))}")
            self.returnTable.setRowCount(len(r["returns"]))
            for i, row in enumerate(r["returns"]):
                self.returnTable.setItem(i, 0, theme.tableItem(f"#{row['ReturnID']}", bold=True))
                self.returnTable.setItem(i, 1, theme.tableItem(theme.dateText(row["RequestDate"])))
                self.returnTable.setItem(i, 2, theme.tableItem(f"#{row['OrderID']}"))
                self.returnTable.setItem(i, 3, theme.tableItem(row["CustomerName"]))
                self.returnTable.setItem(i, 4, theme.statusItem(row["Status"]))
                self.returnTable.setItem(i, 5, theme.tableItem(row["Reason"]))

        hasOrders=d["allOrders"] > 0
        self.pdfButton.setEnabled(True)
        self.invoicesButton.setEnabled(hasOrders)
        if not hasOrders:
            theme.setMessage(self.message, "No orders were placed in this period.", ok=False)

    def fileTag(self):
        start, end=self.period()
        last=end - timedelta(days=1)
        return f"{start:%Y-%m-%d}_to_{last:%Y-%m-%d}"

    def downloadReport(self):
        self.generate()
        if self.data is None:
            return
        path=pdf_export.askPdfPath(self, f"ROSH_Sales_Report_{self.fileTag()}.pdf")
        if not path:
            return
        try:
            pdf_export.saveSalesReportPdf(path, self.data, self.admin["name"])
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        pdf_export.openPdf(path)
        theme.setMessage(self.message, f"Sales report saved to {path}", ok=True)

    def downloadInvoices(self):
        self.generate()
        if self.data is None or not self.data["orderList"]:
            return
        orderIds=[o["OrderID"] for o in self.data["orderList"]]
        path=pdf_export.askPdfPath(self, f"ROSH_Invoices_{self.fileTag()}.pdf")
        if not path:
            return
        try:
            pdf_export.saveInvoicesPdf(path, orderIds)
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        pdf_export.openPdf(path)
        theme.setMessage(self.message, f"{len(orderIds)} invoices saved to {path}", ok=True)

    def downloadReturns(self):
        start, end=self.period()
        if start >= end:
            theme.setMessage(self.message, "The 'From' date must be on or before the 'To' date.", ok=False)
            return
        try:
            ret=pdf_export.loadReturns(start, end)
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        path=pdf_export.askPdfPath(self, f"ROSH_Returns_Report_{self.fileTag()}.pdf")
        if not path:
            return
        try:
            pdf_export.saveReturnsReportPdf(path, ret, start, end, self.admin["name"])
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return
        pdf_export.openPdf(path)
        theme.setMessage(self.message, f"Returns report saved to {path}", ok=True)
