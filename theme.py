import os
from string import Template

from PyQt6.QtCore import Qt, QRectF, QSize
from PyQt6.QtGui import (QBrush, QColor, QFont, QLinearGradient, QPainter,
                         QPainterPath, QPalette, QPen, QPixmap)
from PyQt6.QtWidgets import (QAbstractItemView, QFrame, QHeaderView, QLabel,
                             QMessageBox, QTableWidget, QTableWidgetItem,
                             QVBoxLayout, QWidget)

BASE_DIR=os.path.dirname(os.path.abspath(__file__))
ASSETS=os.path.join(BASE_DIR, "assets")


INK="#111111"        
GOLD="#E8B028"       
GOLD_DARK="#A87B12"  
CREAM="#FAF7F2"     
BORDER="#E6DFD2"
MUTED="#7A7264"
GREEN="#1E7A47"
RED="#B3261E"

STATUS_COLORS={
    "Pending":    ("#8A6100", "#FFF1CC"),
    "Processing": ("#1D4E9E", "#E2ECFF"),
    "Shipped":    ("#5B3BB5", "#ECE6FF"),
    "Delivered":  ("#1E6B3F", "#DDF3E6"),
    "Cancelled":  ("#B3261E", "#FBE3E1"),
    "Requested":  ("#8A6100", "#FFF1CC"),
    "Approved":   ("#1E6B3F", "#DDF3E6"),
    "Rejected":   ("#B3261E", "#FBE3E1"),
    "Paid":       ("#1E6B3F", "#DDF3E6"),
    "Refunded":   ("#5B3BB5", "#ECE6FF"),
}


_QSS=Template("""
* { font-family: "Segoe UI", "Helvetica Neue", "Inter", Arial, sans-serif;
    font-size: 13px; color: $INK; }
QMainWindow, QDialog, QWidget#page { background: $CREAM; }
QLabel { background: transparent; }

QLabel#title      { font-family: Georgia, "Times New Roman", serif; font-size: 28px; font-weight: 700; }
QLabel#subtitle   { color: $MUTED; font-size: 14px; }
QLabel#section    { font-family: Georgia, "Times New Roman", serif; font-size: 17px; font-weight: 700; }
QLabel#fieldLabel { color: $MUTED; font-size: 12px; font-weight: 600; }
QLabel#muted      { color: $MUTED; }
QLabel#price      { font-family: Georgia, "Times New Roman", serif; font-size: 19px; font-weight: 700; }
QLabel#total      { font-family: Georgia, "Times New Roman", serif; font-size: 22px; font-weight: 700; }
QLabel#category   { color: $GOLD_DARK; font-size: 11px; font-weight: 700; }
QLabel#cardName   { font-size: 14px; font-weight: 700; }
QLabel#badge      { background: $GOLD; color: $INK; border-radius: 9px; padding: 2px 9px;
                    font-size: 10px; font-weight: 800; }

QFrame#card        { background: white; border: 1px solid $BORDER; border-radius: 16px; }
QFrame#productCard { background: white; border: 1px solid $BORDER; border-radius: 16px; }
QFrame#productCard:hover { border: 1px solid $GOLD; }
QFrame#stat        { background: white; border: 1px solid $BORDER; border-radius: 14px; }
QLabel#statNumber  { font-family: Georgia, "Times New Roman", serif; font-size: 26px; font-weight: 700; }
QLabel#statLabel   { color: $MUTED; font-size: 12px; font-weight: 600; }
QFrame#banner      { background: $INK; border-radius: 14px; }
QLabel#bannerText  { color: $GOLD; font-size: 13px; font-weight: 600; }
QLabel#bannerSmall { color: #CFC7B5; font-size: 12px; }

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit, QTextEdit, QPlainTextEdit {
    background: white; border: 1px solid $BORDER; border-radius: 9px;
    padding: 8px 10px; selection-background-color: $GOLD; selection-color: $INK; }
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QDateEdit:focus, QTextEdit:focus {
    border: 1px solid $GOLD; }
QLineEdit:read-only { background: #F5F1E8; color: $MUTED; }
QComboBox QAbstractItemView { background: white; border: 1px solid $BORDER; outline: 0;
    selection-background-color: #F7E7B5; selection-color: $INK; }
QCheckBox, QRadioButton { spacing: 8px; background: transparent; }

QComboBox { padding-right: 30px; }
QComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: center right;
    width: 28px; border: none; }
QComboBox::down-arrow { image: url($ARROW_DOWN); width: 9px; height: 6px; }
QDateEdit { padding-right: 30px; }
QDateEdit::drop-down { subcontrol-origin: padding; subcontrol-position: center right;
    width: 28px; border: none; }
QDateEdit::down-arrow { image: url($ARROW_DOWN); width: 9px; height: 6px; }
QCalendarWidget QWidget { alternate-background-color: #FCFAF5; }
QCalendarWidget QToolButton { color: $INK; background: transparent; font-weight: 700; }
QSpinBox, QDoubleSpinBox { padding-right: 26px; }
QSpinBox::up-button, QDoubleSpinBox::up-button { subcontrol-origin: border;
    subcontrol-position: top right; width: 22px; border: none; margin: 4px 4px 0 0; }
QSpinBox::down-button, QDoubleSpinBox::down-button { subcontrol-origin: border;
    subcontrol-position: bottom right; width: 22px; border: none; margin: 0 4px 4px 0; }
QSpinBox::up-button:hover, QSpinBox::down-button:hover,
QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover { background: #F7E7B5; border-radius: 4px; }
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow { image: url($ARROW_UP); width: 9px; height: 6px; }
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow { image: url($ARROW_DOWN); width: 9px; height: 6px; }

QRadioButton::indicator { width: 14px; height: 14px; border-radius: 9px;
    border: 2px solid #BDB29A; background: white; }
QRadioButton::indicator:checked { border: 2px solid $GOLD_DARK;
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5,
                                stop:0 $GOLD, stop:0.5 $GOLD, stop:0.6 white, stop:1 white); }
QCheckBox::indicator { width: 14px; height: 14px; border-radius: 5px;
    border: 2px solid #BDB29A; background: white; }
QCheckBox::indicator:checked { background: $GOLD; border: 2px solid $GOLD_DARK; image: url($CHECK); }
QCheckBox::indicator:disabled { background: #EFEADD; border-color: #DDD5C2; }

QPushButton { background: white; border: 1px solid $BORDER; border-radius: 9px;
    padding: 9px 20px; font-weight: 600; }
QPushButton:hover { border-color: $GOLD; background: #FFFCF3; }
QPushButton:pressed { background: #F7E7B5; }
QPushButton:disabled { color: #B5AEA0; background: #F3EFE7; border-color: #EAE4D6; }
QPushButton#primary { background: $GOLD; border: none; color: $INK; font-weight: 700; }
QPushButton#primary:hover { background: #F2C24A; }
QPushButton#primary:pressed { background: #D9A01C; }
QPushButton#primary:disabled { background: #EDE6D2; color: #A8A08D; }
QPushButton#dark { background: $INK; border: none; color: $GOLD; font-weight: 700; }
QPushButton#dark:hover { background: #2A2A2A; }
QPushButton#danger { color: $RED; border: 1px solid #E5B7B3; }
QPushButton#danger:hover { background: #FBEAE8; border-color: $RED; }
QPushButton#danger:disabled { color: #CDB3B0; border-color: #EFE1DF; background: transparent; }
QPushButton#link { background: transparent; border: none; color: $GOLD_DARK;
    padding: 4px; font-weight: 700; }
QPushButton#link:hover { color: $INK; text-decoration: underline; background: transparent; }
QPushButton#chip { background: #F6F1E6; border: 1px solid $BORDER; border-radius: 14px;
    padding: 5px 14px; font-size: 12px; font-weight: 500; }
QPushButton#chip:hover { border-color: $GOLD; background: #FBF3DA; }

QTableWidget { background: white; border: none;
    gridline-color: transparent; alternate-background-color: #FCFAF5;
    selection-background-color: #F7E7B5; selection-color: $INK; outline: 0; }
QTableWidget::item { padding: 4px 8px; border: none; }
QHeaderView::section { background: #F6F1E6; border: none; border-bottom: 1px solid $BORDER;
    padding: 11px 8px; font-weight: 700; color: #5B5446; }
QTableCornerButton::section { background: #F6F1E6; border: none; }

QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: transparent; width: 11px; margin: 2px; }
QScrollBar::handle:vertical { background: #D8CFBA; border-radius: 4px; min-height: 36px; }
QScrollBar::handle:vertical:hover { background: $GOLD; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar:horizontal { background: transparent; height: 11px; margin: 2px; }
QScrollBar::handle:horizontal { background: #D8CFBA; border-radius: 4px; min-width: 36px; }
QToolTip { background: $INK; color: white; border: none; padding: 5px 8px; }

QFrame#sidebar { background: $INK; }
QFrame#sidebar QLabel { color: #EDE6D6; }
QLabel#sideName { color: white; font-size: 14px; font-weight: 700; }
QLabel#sideRole { color: $GOLD; font-size: 11px; font-weight: 700; }
QLabel#avatar   { background: $GOLD; color: $INK; border-radius: 20px;
                  font-size: 17px; font-weight: 800; }
QFrame#sideLine { background: #2C2C2C; max-height: 1px; min-height: 1px; border: none; }
QPushButton#nav { background: transparent; border: none; border-left: 3px solid transparent;
    border-radius: 0; color: #CFC7B5; text-align: left; padding: 13px 22px;
    font-size: 14px; font-weight: 500; }
QPushButton#nav:hover { background: #1D1D1D; color: white; }
QPushButton#nav:checked { background: #1D1D1D; color: $GOLD; border-left: 3px solid $GOLD;
    font-weight: 700; }
QPushButton#logout { background: transparent; color: #CFC7B5; border: 1px solid #3A3A3A; }
QPushButton#logout:hover { border-color: $GOLD; color: $GOLD; background: transparent; }

QFrame#brandPanel { background: $INK; }
QLabel#brandTagline { color: $GOLD; font-family: Georgia, "Times New Roman", serif;
    font-size: 22px; font-weight: 600; }
QLabel#brandText  { color: #CFC7B5; font-size: 13px; }
QLabel#brandSmall { color: #8F8878; font-size: 11px; font-weight: 600; }
QFrame#goldLine   { background: $GOLD; max-height: 2px; min-height: 2px; border: none; }
""")

def _assetUrl(name):
    return os.path.join(ASSETS, name).replace("\\", "/")


STYLESHEET=_QSS.substitute(INK=INK, GOLD=GOLD, GOLD_DARK=GOLD_DARK, CREAM=CREAM,
                             BORDER=BORDER, MUTED=MUTED, RED=RED,
                             ARROW_UP=_assetUrl("arrow_up.png"),
                             ARROW_DOWN=_assetUrl("arrow_down.png"),
                             CHECK=_assetUrl("check.png"))


def applyTheme(app):
    app.setStyle("Fusion")                     
    palette=app.palette()
    palette.setColor(QPalette.ColorRole.Highlight, QColor(GOLD))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(INK))
    app.setPalette(palette)
    app.setStyleSheet(STYLESHEET)


def money(value):
    if value is None:
        return "-"
    return "Rs. {:,.0f}".format(float(value))


def dateText(value):
    return value.strftime("%d %b %Y") if value else "-"


def sizeText(size):
    if size.lower()=="free":
        return "Free size"
    if size.isdigit():
        return "Size "+size
    return size


class Card(QFrame):

    def __init__(self, padding=20, spacing=12):
        super().__init__()
        self.setObjectName("card")
        self.body=QVBoxLayout(self)
        self.body.setContentsMargins(padding, padding, padding, padding)
        self.body.setSpacing(spacing)


class PageHeader(QWidget):

    def __init__(self, title, subtitle=""):
        super().__init__()
        layout=QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        t=QLabel(title)
        t.setObjectName("title")
        layout.addWidget(t)
        if subtitle:
            s=QLabel(subtitle)
            s.setObjectName("subtitle")
            layout.addWidget(s)


def fieldLabel(text):
    label=QLabel(text)
    label.setObjectName("fieldLabel")
    return label


def setMessage(label, text, ok=True):
    colour=GREEN if ok else RED
    label.setStyleSheet(f"color: {colour}; font-weight: 700;")
    label.setWordWrap(True)
    label.setText(text)


def stylePill(label, status):
    fg, bg=STATUS_COLORS.get(status, (INK, "#EEE"))
    label.setText(status)
    label.setStyleSheet(f"background: {bg}; color: {fg}; border-radius: 11px;"
                        "padding: 4px 14px; font-weight: 700; font-size: 12px;")


def showError(parent, text):
    QMessageBox.warning(parent, "ROSH", text)


def askYesNo(parent, text):
    answer=QMessageBox.question(parent, "ROSH", text,
                                  QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                  QMessageBox.StandardButton.No)
    return answer == QMessageBox.StandardButton.Yes


def makeTable(headers, stretchColumn=0, rowHeight=46):
    table=QTableWidget(0, len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(rowHeight)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
    table.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
    header=table.horizontalHeader()
    header.setHighlightSections(False)
    header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    for col in range(len(headers)):
        mode=(QHeaderView.ResizeMode.Stretch if col == stretchColumn
                else QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(col, mode)
    return table


def tableItem(text, align="left", data=None, bold=False, color=None):
    item=QTableWidgetItem(str(text))
    horizontal={"left": Qt.AlignmentFlag.AlignLeft,
                  "right": Qt.AlignmentFlag.AlignRight,
                  "center": Qt.AlignmentFlag.AlignHCenter}[align]
    item.setTextAlignment(horizontal | Qt.AlignmentFlag.AlignVCenter)
    if data is not None:
        item.setData(Qt.ItemDataRole.UserRole, data)
    if bold:
        font=item.font()
        font.setBold(True)
        item.setFont(font)
    if color:
        item.setForeground(QColor(color))
    return item


def statusItem(status):
    fg, _=STATUS_COLORS.get(status, (INK, ""))
    return tableItem(status, bold=True, color=fg)


_pixmapCache={}

_TINTS={
    "Abayas":         ("#2B2B2B", "#0A0A0A"),
    "Kimonos":        ("#33283A", "#0E0A12"),
    "Hijabs":         ("#2A3333", "#0A1010"),
    "Niqabs":         ("#2B2B33", "#0A0A10"),
    "Namaz Chadars":  ("#332E26", "#100D08"),
    "Prayer & Umrah": ("#26332E", "#08100D"),
    "Kids":           ("#3A2B33", "#120A0E"),
    "Accessories":    ("#33302A", "#100E0A"),
}


def logoPixmap(height):
    key=("logo", height)
    if key not in _pixmapCache:
        pm=QPixmap(os.path.join(ASSETS, "logo.png"))
        pm=pm.scaledToHeight(height * 2, Qt.TransformationMode.SmoothTransformation)
        pm.setDevicePixelRatio(2)
        _pixmapCache[key]=pm
    return _pixmapCache[key]


def _findProductPhoto(productId):
    for ext in ("jpg", "jpeg", "png", "webp"):
        path=os.path.join(ASSETS, "products", f"{productId}.{ext}")
        if os.path.exists(path):
            return path
    return None


def productPixmap(productId, name, category, width, height):
   
    key=(productId, width, height)
    if key in _pixmapCache:
        return _pixmapCache[key]

    scale=2                                  
    pm=QPixmap(width * scale, height * scale)
    pm.setDevicePixelRatio(scale)
    pm.fill(Qt.GlobalColor.transparent)
    p=QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

    clip=QPainterPath()                       
    clip.addRoundedRect(QRectF(0, 0, width, height), 12, 12)
    p.setClipPath(clip)

    photoPath=_findProductPhoto(productId)
    photo=QPixmap(photoPath) if photoPath else QPixmap()
    if not photo.isNull():
        scaled=photo.scaled(QSize(width * scale, height * scale),Qt.AspectRatioMode.KeepAspectRatioByExpanding,Qt.TransformationMode.SmoothTransformation)
        left=(scaled.width()-width*scale)//2
        top=(scaled.height()-height*scale)//2
        p.drawPixmap(QRectF(0, 0, width, height), scaled,
                     QRectF(left, top, width * scale, height * scale))
    else:
        topColor, bottomColor=_TINTS.get(category, ("#2B2B2B", "#0A0A0A"))
        grad=QLinearGradient(0, 0, width, height)
        grad.setColorAt(0, QColor(topColor))
        grad.setColorAt(1, QColor(bottomColor))
        p.fillRect(QRectF(0, 0, width, height), QBrush(grad))

        gold=QColor(GOLD)
        frame=QColor(GOLD)
        frame.setAlpha(110)
        pen=QPen(frame)
        pen.setWidthF(0.9)
        p.setPen(pen)
        inset=min(width, height) * 0.07
        p.drawRoundedRect(QRectF(inset,inset,width-2*inset,height-2*inset), 8, 8)

        if height >= 90:                        
            p.setPen(gold)
            font=QFont("Georgia")
            font.setPixelSize(int(height * 0.40))
            p.setFont(font)
            p.drawText(QRectF(0, 0, width, height * 0.80),
                       Qt.AlignmentFlag.AlignCenter, name[:1].upper())
            small=QFont("Segoe UI")
            small.setPixelSize(max(9, int(height * 0.065)))
            small.setBold(True)
            small.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2.5)
            p.setFont(small)
            p.drawText(QRectF(0, height * 0.68, width, height * 0.2),
                       Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                       category.upper())
        else:                                   
            p.setPen(gold)
            font=QFont("Georgia")
            font.setPixelSize(int(height * 0.50))
            p.setFont(font)
            p.drawText(QRectF(0, 0, width, height), Qt.AlignmentFlag.AlignCenter,
                       name[:1].upper())
    p.end()
    _pixmapCache[key]=pm
    return pm
