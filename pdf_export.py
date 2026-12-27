import os
from datetime import datetime

from PyQt6.QtCore import QMarginsF, QRectF, Qt, QUrl
from PyQt6.QtGui import (QColor, QDesktopServices, QFont, QPageSize, QPainter,
                         QPdfWriter, QPen, QPixmap)
from PyQt6.QtWidgets import QFileDialog

import db
import theme


STORE_LINES=["ROSH", "Modest wear online store", "Karachi, Pakistan", "rosh.com.pk"]

BLUE="#4F81BD"
BLUE_LINE="#4F81BD"
BLUE_LIGHT="#DCE6F2"
BAR_TEXT="#10284A"
INK="#111111"
MUTED="#6B6B6B"

PAGE_W, PAGE_H=595.0, 842.0
MARGIN=28.0
DPI=300

SANS="Calibri"


def font(size, bold=False, italic=False):
    f=QFont(SANS)
    f.setStyleHint(QFont.StyleHint.SansSerif)
    f.setPointSizeF(size * 72.0 / DPI)
    f.setBold(bold)
    f.setItalic(italic)
    return f


def _flags(*parts):
    value=0
    for part in parts:
        value |= int(part.value)
    return value


LEFT=_flags(Qt.AlignmentFlag.AlignLeft, Qt.AlignmentFlag.AlignVCenter)
RIGHT=_flags(Qt.AlignmentFlag.AlignRight, Qt.AlignmentFlag.AlignVCenter)
CENTER=_flags(Qt.AlignmentFlag.AlignHCenter, Qt.AlignmentFlag.AlignVCenter)
ALIGNS={"left": LEFT, "right": RIGHT, "center": CENTER}


class PdfCanvas:

    def __init__(self, path, title, footer=""):
        self.writer=QPdfWriter(path)
        self.writer.setResolution(DPI)
        self.writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        self.writer.setPageMargins(QMarginsF(0, 0, 0, 0))
        self.writer.setTitle(title)
        self.writer.setCreator("ROSH")
        self.p=QPainter()
        if not self.p.begin(self.writer):
            raise db.AppError("Could not write the PDF file.\n"
                              "If a file with that name is open in a PDF viewer, close it and try again.")
        self.p.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.p.scale(DPI / 72.0, DPI / 72.0)
        self.footer=footer
        self.page=1
        self.totalPages=None

    def newPage(self):
        self.drawFooter()
        self.writer.newPage()
        self.page+=1

    def finish(self):
        self.drawFooter()
        self.p.end()

    def drawFooter(self):
        if not self.footer:
            return
        y=PAGE_H - 22
        self.line(MARGIN, y - 4, PAGE_W - MARGIN, y - 4, BLUE_LINE, 0.6)
        self.text(MARGIN, y, 380, 12, self.footer, font(7.5), MUTED)
        pageText=f"Page {self.page}" + (f" of {self.totalPages}" if self.totalPages else "")
        self.text(PAGE_W - MARGIN - 150, y, 150, 12, pageText, font(7.5), MUTED, "right")

    def box(self, x, y, w, h, fill=None, border=BLUE_LINE, width=0.7):
        self.p.setPen(QPen(QColor(border), width) if border else Qt.PenStyle.NoPen)
        self.p.setBrush(QColor(fill) if fill else Qt.BrushStyle.NoBrush)
        self.p.drawRect(QRectF(x, y, w, h))

    def line(self, x1, y1, x2, y2, color=BLUE_LINE, width=0.7, dashed=False):
        pen=QPen(QColor(color), width)
        if dashed:
            pen.setStyle(Qt.PenStyle.DashLine)
        self.p.setPen(pen)
        self.p.drawLine(QRectF(x1, y1, 0, 0).topLeft(), QRectF(x2, y2, 0, 0).topLeft())

    def text(self, x, y, w, h, value, f, color=INK, align="left", pad=0.0):
        self.p.setFont(f)
        self.p.setPen(QColor(color))
        rect=QRectF(x + pad, y, max(1.0, w - 2 * pad), h)
        value=self.p.fontMetrics().elidedText(str(value), Qt.TextElideMode.ElideRight,
                                              int(rect.width() * DPI / 72.0))
        self.p.drawText(rect, ALIGNS[align], value)

    def cell(self, x, y, w, h, value="", fill=None, bold=False, size=8.5, color=INK,
             align="left"):
        self.box(x, y, w, h, fill=fill)
        if value != "":
            self.text(x, y, w, h, value, font(size, bold), color, align, pad=4)

    def bar(self, x, y, w, h, value="", align="left", size=8.5):
        self.cell(x, y, w, h, value, fill=BLUE, bold=True, size=size, color=BAR_TEXT, align=align)

    def logo(self, x, y, h):
        pm=QPixmap(os.path.join(theme.ASSETS, "logo.png"))
        if pm.isNull():
            return 0
        w=h * pm.width() / pm.height()
        self.p.drawPixmap(QRectF(x, y, w, h), pm, QRectF(pm.rect()))
        return w


def money(value):
    return theme.money(value)


def dateText(value):
    return value.strftime("%d %b %Y") if value else "-"


_ONES=["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
       "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen",
       "Eighteen", "Nineteen"]
_TENS=["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]


def _under1000(n):
    words=[]
    if n >= 100:
        words.append(_ONES[n // 100] + " Hundred")
        n%=100
    if n >= 20:
        words.append(_TENS[n // 10] + ("-" + _ONES[n % 10] if n % 10 else ""))
    elif n:
        words.append(_ONES[n])
    return " ".join(words)


def amountInWords(value):
    n=int(round(float(value or 0)))
    if n == 0:
        return "Rupees Zero Only"
    parts=[]
    for size, name in ((10**9, "Billion"), (10**6, "Million"), (1000, "Thousand"), (1, "")):
        if n >= size:
            parts.append((_under1000(n // size) + " " + name).strip())
            n%=size
    return "Rupees " + " ".join(parts) + " Only"


def loadInvoice(orderId, customerId=None):
    sql=("SELECT o.OrderID, o.OrderDate, o.Status, o.TotalAmount, o.CustomerID, "
         "       c.FullName, c.Email, c.Phone, a.Street, a.City, a.Province, a.PostalCode, "
         "       p.Method, p.PaymentStatus, p.PaidAt, ad.FullName AS AdminName "
         "FROM ORDERS o "
         "JOIN CUSTOMER c ON c.CustomerID = o.CustomerID "
         "JOIN ADDRESS a ON a.AddressID = o.AddressID "
         "LEFT JOIN PAYMENT p ON p.OrderID = o.OrderID "
         "LEFT JOIN ADMIN ad ON ad.AdminID = o.AdminID "
         "WHERE o.OrderID = ?")
    params=[orderId]
    if customerId is not None:
        sql+=" AND o.CustomerID = ?"
        params.append(customerId)
    order=db.fetchOne(sql, tuple(params))
    if order is None:
        raise db.AppError(f"Order #{orderId} was not found.")
    items=db.fetchAll(
        "SELECT oi.Quantity, oi.UnitPrice, v.Size, pr.ProductName, cat.CategoryName "
        "FROM ORDER_ITEM oi "
        "JOIN PRODUCT_VARIANT v ON v.VariantID = oi.VariantID "
        "JOIN PRODUCT pr ON pr.ProductID = v.ProductID "
        "JOIN CATEGORY cat ON cat.CategoryID = pr.CategoryID "
        "WHERE oi.OrderID = ? ORDER BY oi.OrderItemID", (orderId,))
    refund=db.fetchOne(
        "SELECT COALESCE(SUM(ri.Quantity * oi.UnitPrice), 0) AS Refunded "
        "FROM RETURN_REQUEST rr "
        "JOIN RETURN_ITEM ri ON ri.ReturnID = rr.ReturnID "
        "JOIN ORDER_ITEM oi ON oi.OrderItemID = ri.OrderItemID "
        "WHERE rr.OrderID = ? AND rr.Status = 'Approved'", (orderId,))
    return {"order": order, "items": items, "refunded": float(refund["Refunded"] or 0)}


HEADER_H=36 + 16 * 6
TABLE_HEAD=18
ITEM_ROW=15
INVOICE_FIXED=HEADER_H + 10 + TABLE_HEAD + 18 + 10 + 16 + 20 + 14
HALF_ROWS=8


def _drawInvoiceCopy(c, inv, top, bodyHeight, items, copyLabel, isLast, pageNote=""):
    o=inv["order"]
    x0=MARGIN
    W=PAGE_W - 2 * MARGIN
    half=W / 2
    y=top

    c.text(x0, y - 12, W, 10, (copyLabel + ("   " + pageNote if pageNote else "")).upper(),
           font(6.5, bold=True), MUTED, "right")

    c.box(x0, y, half, 36)
    logoW=c.logo(x0 + 8, y + 5, 26)
    c.text(x0 + 14 + logoW, y, half - 20 - logoW, 36, "INVOICE", font(19, bold=True), INK)
    labelW, colonW=60, 14
    for i, (label, value) in enumerate((("No", f"INV-{o['OrderID']}"),
                                        ("Date", dateText(o["OrderDate"])))):
        ry=y + i * 18
        c.cell(x0 + half, ry, labelW, 18, label)
        c.cell(x0 + half + labelW, ry, colonW, 18, ":", align="center")
        c.cell(x0 + half + labelW + colonW, ry, half - labelW - colonW, 18, value, bold=True)
    y+=36

    c.bar(x0, y, half, 16, "Received From")
    c.bar(x0 + half, y, half, 16, "Delivered To")
    y+=16
    cityLine=", ".join(part for part in (o["City"], o["Province"]) if part)
    if o["PostalCode"]:
        cityLine+=" " + o["PostalCode"]
    left=STORE_LINES[:4] + [""] * (4 - len(STORE_LINES[:4]))
    right=[o["FullName"], o["Street"], cityLine, o["Phone"]]
    for l, r in zip(left, right):
        c.cell(x0, y, half, 16, l, bold=(l == STORE_LINES[0]))
        c.cell(x0 + half, y, half, 16, r, bold=(r == o["FullName"]))
        y+=16
    attnW=50
    c.bar(x0, y, attnW, 16, "Attn")
    c.cell(x0 + attnW, y, half - attnW, 16, o["AdminName"] or "Order desk")
    c.bar(x0 + half, y, attnW, 16, "Attn")
    c.cell(x0 + half + attnW, y, half - attnW, 16, o["Email"])
    y+=16 + 10

    cols=[("Quantity", 54, "center"), ("Description", None, "left"), ("Size", 70, "center"),
          ("Unit Price", 82, "right"), ("Amount", 90, "right")]
    fixed=sum(w for _, w, _ in cols if w)
    widths=[w if w else W - fixed for _, w, _ in cols]
    cx=x0
    for (title, _, _), w in zip(cols, widths):
        c.bar(cx, y, w, TABLE_HEAD, title, align="center")
        cx+=w
    y+=TABLE_HEAD
    c.line(x0, y, x0 + W, y, BAR_TEXT, 1.4)
    c.box(x0, y, W, bodyHeight)
    cx=x0
    for w in widths[:-1]:
        cx+=w
        c.line(cx, y, cx, y + bodyHeight)
    ry=y + 4
    for item in items:
        desc=f"{item['ProductName']}  ({item['CategoryName']})"
        values=[str(item["Quantity"]), desc, theme.sizeText(item["Size"]),
                money(item["UnitPrice"]), money(float(item["UnitPrice"]) * item["Quantity"])]
        cx=x0
        for value, w, (_, _, align) in zip(values, widths, cols):
            c.text(cx, ry, w, ITEM_ROW, value, font(8.5), INK, align, pad=5)
            cx+=w
        ry+=ITEM_ROW
    y+=bodyHeight

    labelX=x0 + widths[0] + widths[1] + widths[2]
    if isLast:
        c.cell(x0, y, labelX - x0, 18, amountInWords(o["TotalAmount"]), size=7.5, color=MUTED)
        c.bar(labelX, y, widths[3], 18, "TOTAL", align="center")
        c.cell(labelX + widths[3], y, widths[4], 18, money(o["TotalAmount"]), bold=True,
               size=9.5, align="right")
    else:
        c.cell(x0, y, W, 18, "Continued on next page...", size=7.5, color=MUTED, align="right")
    y+=18 + 10

    payStatus=o["PaymentStatus"] or "Pending"
    if inv["refunded"] > 0:
        payStatus+=f" (returned {money(inv['refunded'])})"
    strip=[("Order No", f"#{o['OrderID']}", 80), ("Payment Method", o["Method"] or "-", 110),
           ("Payment Status", payStatus, 130), ("Order Status", o["Status"], 90),
           ("Received by", "", None)]
    fixed=sum(w for _, _, w in strip if w)
    cx=x0
    for title, value, w in strip:
        w=w or W - fixed
        c.bar(cx, y, w, 16, title, align="center")
        c.cell(cx, y + 16, w, 20, value, align="center", size=8)
        cx+=w
    y+=36
    c.text(x0, y + 2, W, 10,
           "Thank you for shopping with ROSH.  This is a computer-generated invoice.",
           font(6.5, italic=True), MUTED, "center")


def drawInvoices(c, invoices):
    usable=PAGE_H - 2 * MARGIN - 14
    fullRows=int((usable - INVOICE_FIXED - 8) // ITEM_ROW)
    first=True
    for inv in invoices:
        if not first:
            c.newPage()
        first=False
        items=inv["items"]
        if len(items) <= HALF_ROWS:
            halfH=PAGE_H / 2
            body=halfH - MARGIN - 12 - INVOICE_FIXED - 10
            _drawInvoiceCopy(c, inv, MARGIN + 12, body, items, "Customer copy", True)
            c.line(12, halfH, PAGE_W - 12, halfH, "#9AA9BD", 0.6, dashed=True)
            _drawInvoiceCopy(c, inv, halfH + 22, body, items, "Store copy", True)
        else:
            chunks=[items[i:i + fullRows] for i in range(0, len(items), fullRows)]
            body=fullRows * ITEM_ROW + 8
            for n, chunk in enumerate(chunks):
                if n:
                    c.newPage()
                note=f"page {n + 1} of {len(chunks)}" if len(chunks) > 1 else ""
                _drawInvoiceCopy(c, inv, MARGIN + 12, body, chunk, "Customer copy",
                                 n == len(chunks) - 1, note)


def saveInvoicesPdf(path, orderIds, customerId=None):
    invoices=[loadInvoice(orderId, customerId) for orderId in orderIds]
    if not invoices:
        raise db.AppError("There are no orders to make invoices for.")
    title=(f"Invoice INV-{orderIds[0]}" if len(orderIds) == 1 else f"ROSH invoices ({len(orderIds)})")
    c=PdfCanvas(path, title)
    try:
        drawInvoices(c, invoices)
    finally:
        c.finish()
    return path


def loadSales(start, end):
    summaryRows, categories, products, orders=db.fetchSets(
        "EXEC dbo.sp_SalesReport @From = ?, @To = ?", (start, end))
    summary=summaryRows[0]

    gross=float(summary["Gross"] or 0)
    refunded=float(summary["Refunded"] or 0)
    valid=int(summary["ValidOrders"] or 0)
    itemsSold=sum(int(row["Qty"] or 0) for row in categories)
    statusCounts={s: 0 for s in ("Pending", "Processing", "Shipped", "Delivered", "Cancelled")}
    for o in orders:
        statusCounts[o["Status"]]=statusCounts.get(o["Status"], 0) + 1
    return {
        "start": start, "end": end,
        "gross": gross, "refunded": refunded, "net": gross - refunded,
        "returns": int(summary["ReturnCount"] or 0),
        "orders": valid, "allOrders": int(summary["AllOrders"] or 0),
        "cancelled": int(summary["CancelledOrders"] or 0),
        "cancelledValue": float(summary["CancelledValue"] or 0),
        "collected": float(summary["Collected"] or 0),
        "outstanding": float(summary["Outstanding"] or 0),
        "itemsSold": itemsSold,
        "average": gross / valid if valid else 0.0,
        "categories": categories, "products": products[:10], "orderList": orders,
        "statusCounts": statusCounts,
    }


def loadReturns(start, end):
    summary, categories, products, returns=db.fetchSets(
        "EXEC dbo.sp_ReturnReport @From = ?, @To = ?", (start, end))
    return {"summary": summary[0], "categories": categories,
            "products": products, "returns": returns}


def periodText(data):
    from datetime import timedelta
    last=data["end"] - timedelta(days=1)
    return f"{dateText(data['start'])}  to  {dateText(last)}"


def _section(c, y, title, need=60):
    if y + need > PAGE_H - 40:
        c.newPage()
        y=MARGIN
    c.bar(MARGIN, y, PAGE_W - 2 * MARGIN, 18, title, size=9.5)
    return y + 18


def _gridTable(c, y, cols, rows, totalRow=None, rowH=16):
    W=PAGE_W - 2 * MARGIN
    fixed=sum(w for _, w, _ in cols if w)
    widths=[w if w else W - fixed for _, w, _ in cols]

    def header(y):
        cx=MARGIN
        for (title, _, align), w in zip(cols, widths):
            c.cell(cx, y, w, 16, title, fill=BLUE_LIGHT, bold=True, size=8, color=BAR_TEXT,
                   align=align)
            cx+=w
        return y + 16

    y=header(y)
    allRows=list(rows) + ([totalRow] if totalRow else [])
    for n, row in enumerate(allRows):
        if y + rowH > PAGE_H - 40:
            c.newPage()
            y=header(MARGIN)
        isTotal=totalRow is not None and n == len(allRows) - 1
        cx=MARGIN
        for value, (_, _, align), w in zip(row, cols, widths):
            color, bold=INK, isTotal
            if isinstance(value, tuple):
                value, color=value
                bold=True
            c.cell(cx, y, w, rowH, value, fill=BLUE_LIGHT if isTotal else None, bold=bold,
                   size=8, color=color, align=align)
            cx+=w
        y+=rowH
    return y


def _drawSalesReport(c, data, adminName):
    W=PAGE_W - 2 * MARGIN
    half=W / 2
    x0, y=MARGIN, MARGIN

    c.box(x0, y, half, 48)
    logoW=c.logo(x0 + 8, y + 7, 34)
    c.text(x0 + 14 + logoW, y, half - 20 - logoW, 48, "SALES REPORT", font(19, bold=True))
    labelW, colonW=60, 14
    details=[("Period", periodText(data)),
             ("Generated", datetime.now().strftime("%d %b %Y, %I:%M %p")),
             ("By", adminName or "Administrator")]
    for i, (label, value) in enumerate(details):
        ry=y + i * 16
        c.cell(x0 + half, ry, labelW, 16, label)
        c.cell(x0 + half + labelW, ry, colonW, 16, ":", align="center")
        c.cell(x0 + half + labelW + colonW, ry, half - labelW - colonW, 16, value, bold=True)
    y+=48 + 14

    y=_section(c, y, "Summary")
    tiles=[[("Gross sales", money(data["gross"])),
            ("Returns refunded", money(data["refunded"])),
            ("Net sales", money(data["net"])),
            ("Average order value", money(data["average"]))],
           [("Orders (excl. cancelled)", str(data["orders"])),
            ("Items sold", str(data["itemsSold"])),
            ("Payments collected", money(data["collected"])),
            ("Awaiting payment", money(data["outstanding"]))]]
    tileW=W / 4
    for row in tiles:
        for i, (label, value) in enumerate(row):
            c.cell(x0 + i * tileW, y, tileW, 15, label, fill=BLUE_LIGHT, size=7.5,
                   color=BAR_TEXT, align="center")
            c.cell(x0 + i * tileW, y + 15, tileW, 24, value, bold=True, size=12, align="center")
        y+=39
    y+=14

    y=_section(c, y, "Orders by status")
    counts=list(data["statusCounts"].items()) + [("All orders", data["allOrders"])]
    cellW=W / len(counts)
    for i, (status, count) in enumerate(counts):
        fg=theme.STATUS_COLORS.get(status, (BAR_TEXT, ""))[0]
        c.cell(x0 + i * cellW, y, cellW, 15, status, fill=BLUE_LIGHT, size=7.5, color=BAR_TEXT,
               align="center")
        c.cell(x0 + i * cellW, y + 15, cellW, 20, str(count), bold=True, size=11, color=fg,
               align="center")
    y+=35
    if data["cancelled"]:
        c.text(x0, y + 2, W, 10, f"Cancelled orders were worth {money(data['cancelledValue'])} "
               "and are left out of every sales figure.", font(7, italic=True), MUTED)
        y+=12
    y+=14

    y=_section(c, y, "Sales by category", need=16 * (len(data["categories"]) + 2) + 20)
    gross=data["gross"] or 1
    catCols=[("Category", 130, "left"), ("Qty sold", 60, "center"), ("Revenue", 95, "right"),
             ("Share", 55, "center"), ("", None, "left")]
    rowsY=y + 16
    catRows=[[row["CategoryName"], str(row["Qty"]), money(row["Revenue"]),
              f"{100 * float(row['Revenue']) / gross:.1f}%", ""] for row in data["categories"]]
    if not catRows:
        catRows=[["No sales in this period", "", "", "", ""]]
    endY=_gridTable(c, y, catCols, catRows)
    barX=x0 + 130 + 60 + 95 + 55 + 6
    barMax=W - (130 + 60 + 95 + 55) - 12
    top=max((float(r["Revenue"]) for r in data["categories"]), default=0) or 1
    if endY > rowsY:
        for i, row in enumerate(data["categories"]):
            w=barMax * float(row["Revenue"]) / top
            c.box(barX, rowsY + i * 16 + 4, max(w, 1), 8, fill=BLUE, border=None)
    y=endY + 14

    y=_section(c, y, "Top 10 products by revenue")
    prodCols=[("#", 26, "center"), ("Product", None, "left"), ("Category", 110, "left"),
              ("Qty sold", 60, "center"), ("Revenue", 95, "right")]
    prodRows=[[str(i + 1), row["ProductName"], row["CategoryName"], str(row["Qty"]),
               money(row["Revenue"])] for i, row in enumerate(data["products"])]
    if not prodRows:
        prodRows=[["", "No sales in this period", "", "", ""]]
    y=_gridTable(c, y, prodCols, prodRows) + 14

    y=_section(c, y, f"Order register ({data['allOrders']} orders)")
    regCols=[("Order No", 60, "center"), ("Date", 72, "center"), ("Customer", None, "left"),
             ("Payment", 140, "left"), ("Status", 72, "center"), ("Total", 85, "right")]
    regRows=[]
    for o in data["orderList"]:
        fg=theme.STATUS_COLORS.get(o["Status"], (INK, ""))[0]
        regRows.append([f"#{o['OrderID']}", dateText(o["OrderDate"]), o["CustomerName"],
                        f"{o['Method'] or '-'} - {o['PaymentStatus'] or 'Pending'}",
                        (o["Status"], fg), money(o["TotalAmount"])])
    if not regRows:
        regRows=[["", "", "No orders in this period", "", "", ""]]
        total=None
    else:
        total=["", "", "Gross sales (cancelled orders excluded)", "", "", money(data["gross"])]
    y=_gridTable(c, y, regCols, regRows, totalRow=total) + 10

    notes=("Gross sales = order totals excluding cancelled orders.  Net sales = gross sales minus "
           "the value of items in approved returns.  Payments collected includes orders later "
           "refunded.  Awaiting payment = mostly Cash on Delivery orders not yet delivered.")
    if y + 30 > PAGE_H - 40:
        c.newPage()
        y=MARGIN
    c.p.setFont(font(7, italic=True))
    c.p.setPen(QColor(MUTED))
    c.p.drawText(QRectF(x0, y, W, 30),
                 _flags(Qt.AlignmentFlag.AlignLeft, Qt.AlignmentFlag.AlignTop,
                        Qt.TextFlag.TextWordWrap), notes)


def saveSalesReportPdf(path, data, adminName=""):
    footer=f"ROSH sales report  -  {periodText(data)}"
    countPath=path + ".tmp"
    c=PdfCanvas(countPath, "count", footer)
    try:
        _drawSalesReport(c, data, adminName)
    finally:
        c.finish()
    pages=c.page
    try:
        os.remove(countPath)
    except OSError:
        pass
    c=PdfCanvas(path, "ROSH Sales Report", footer)
    c.totalPages=pages
    try:
        _drawSalesReport(c, data, adminName)
    finally:
        c.finish()
    return path


def _pick(row, *names):
    for name in names:
        if name in row and row[name] is not None:
            return row[name]
    return 0


def _drawReturnsReport(c, ret, period, adminName):
    W=PAGE_W - 2 * MARGIN
    half=W / 2
    x0, y=MARGIN, MARGIN
    s=ret["summary"]

    c.box(x0, y, half, 48)
    logoW=c.logo(x0 + 8, y + 7, 34)
    c.text(x0 + 14 + logoW, y, half - 20 - logoW, 48, "RETURNS REPORT", font(19, bold=True))
    labelW, colonW=60, 14
    details=[("Period", period),
             ("Generated", datetime.now().strftime("%d %b %Y, %I:%M %p")),
             ("By", adminName or "Administrator")]
    for i, (label, value) in enumerate(details):
        ry=y + i * 16
        c.cell(x0 + half, ry, labelW, 16, label)
        c.cell(x0 + half + labelW, ry, colonW, 16, ":", align="center")
        c.cell(x0 + half + labelW + colonW, ry, half - labelW - colonW, 16, value, bold=True)
    y+=48 + 14

    approved=int(_pick(s, "approved", "Approved"))
    rejected=int(_pick(s, "rejected", "Rejected"))
    decided=approved + rejected
    rate=f"{100 * approved / decided:.0f}%" if decided else "-"
    y=_section(c, y, "Summary")
    tiles=[[("Return requests", str(_pick(s, "allreq", "TotalRequests"))),
            ("Pending", str(_pick(s, "pending", "Requested"))),
            ("Approved", str(approved)),
            ("Rejected", str(rejected))],
           [("Units returned", str(_pick(s, "unitsreturn", "ItemsReturned"))),
            ("Refunded", money(_pick(s, "refunded", "RefundedValue"))),
            ("Awaiting decision", money(_pick(s, "pendingval", "AwaitingValue"))),
            ("Approval rate", rate)]]
    tileW=W / 4
    for row in tiles:
        for i, (label, value) in enumerate(row):
            c.cell(x0 + i * tileW, y, tileW, 15, label, fill=BLUE_LIGHT, size=7.5,
                   color=BAR_TEXT, align="center")
            c.cell(x0 + i * tileW, y + 15, tileW, 24, value, bold=True, size=12, align="center")
        y+=39
    y+=14

    y=_section(c, y, "Refunds by category (approved returns)")
    catRows=[]
    for r in ret["categories"]:
        qty=_pick(r, "Qty", "QtyReturned")
        refund=_pick(r, "refund", "Refund", "RefundedValue")
        if qty or refund:
            catRows.append([r["CategoryName"], str(qty), money(refund)])
    if not catRows:
        catRows=[["No approved returns in this period", "", ""]]
    y=_gridTable(c, y, [("Category", None, "left"), ("Units", 80, "center"),
                        ("Refunded", 110, "right")], catRows) + 14

    y=_section(c, y, "Refunds by product (approved returns)")
    prodRows=[]
    for r in ret["products"]:
        qty=_pick(r, "Qty", "QtyReturned")
        refund=_pick(r, "Refund", "refund", "RefundedValue")
        if qty or refund:
            prodRows.append([str(len(prodRows) + 1), r["ProductName"], r["CategoryName"],
                             str(qty), money(refund)])
    if not prodRows:
        prodRows=[["", "No approved returns in this period", "", "", ""]]
    y=_gridTable(c, y, [("#", 26, "center"), ("Product", None, "left"), ("Category", 110, "left"),
                        ("Units", 60, "center"), ("Refunded", 95, "right")], prodRows) + 14

    y=_section(c, y, f"All return requests ({len(ret['returns'])})")
    listRows=[]
    for r in ret["returns"]:
        fg=theme.STATUS_COLORS.get(r["Status"], (INK, ""))[0]
        listRows.append([f"#{r['ReturnID']}", dateText(r["RequestDate"]), f"#{r['OrderID']}",
                         r["CustomerName"], (r["Status"], fg), r["Reason"] or "",
                         r.get("AdminName") or r.get("ProcessedBy") or "-"])
    if not listRows:
        listRows=[["", "", "", "No return requests in this period", "", "", ""]]
    y=_gridTable(c, y, [("Return", 46, "center"), ("Date", 66, "center"), ("Order", 48, "center"),
                        ("Customer", 100, "left"), ("Status", 62, "center"),
                        ("Reason", None, "left"), ("Processed by", 82, "left")], listRows) + 10

    if y + 20 > PAGE_H - 40:
        c.newPage()
        y=MARGIN
    c.text(x0, y, W, 12, "Refunded = units x the price the customer paid, for approved returns only.  "
           "Approval rate = approved / (approved + rejected).", font(7, italic=True), MUTED)


def saveReturnsReportPdf(path, ret, start, end, adminName=""):
    period=periodText({"start": start, "end": end})
    footer=f"ROSH returns report  -  {period}"
    countPath=path + ".tmp"
    c=PdfCanvas(countPath, "count", footer)
    try:
        _drawReturnsReport(c, ret, period, adminName)
    finally:
        c.finish()
    pages=c.page
    try:
        os.remove(countPath)
    except OSError:
        pass
    c=PdfCanvas(path, "ROSH Returns Report", footer)
    c.totalPages=pages
    try:
        _drawReturnsReport(c, ret, period, adminName)
    finally:
        c.finish()
    return path

def askPdfPath(parent, defaultName):
    folder=os.path.join(os.path.expanduser("~"), "Downloads")
    if not os.path.isdir(folder):
        folder=os.path.expanduser("~")
    path, _=QFileDialog.getSaveFileName(parent, "Save PDF", os.path.join(folder, defaultName),
                                        "PDF files (*.pdf)")
    if not path:
        return None
    if not path.lower().endswith(".pdf"):
        path+=".pdf"
    return path


def openPdf(path):
    QDesktopServices.openUrl(QUrl.fromLocalFile(path))


def downloadInvoice(parent, orderId, customerId=None):
    path=askPdfPath(parent, f"Invoice_INV-{orderId}.pdf")
    if not path:
        return None
    saveInvoicesPdf(path, [orderId], customerId)
    openPdf(path)
    return path
