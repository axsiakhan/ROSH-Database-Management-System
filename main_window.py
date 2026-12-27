from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow,
                             QPushButton, QStackedWidget, QVBoxLayout, QWidget)

import db
import theme


class MainWindow(QMainWindow):
    logoutRequested=pyqtSignal()
    loginRequested=pyqtSignal()       

    def __init__(self, user):
        super().__init__()
        self.user=user
        self.pages={}           
        self.navButtons={}     

        role={"admin": "Administrator", "customer": "Customer"}.get(user["role"], "Guest")
        self.setWindowTitle(f"ROSH - {role}")
        self.setWindowIcon(QIcon(theme.ASSETS + "/logo.png"))
        self.resize(1260, 780)
        self.setMinimumSize(1080, 680)

        central=QWidget()
        central.setObjectName("page")
        root=QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.setCentralWidget(central)

        self.stack=QStackedWidget()
        self.sidebar=self.buildSidebar()
        root.addWidget(self.sidebar)
        root.addWidget(self.stack, 1)

        if user["role"] == "admin":
            self.buildAdminPages()
        elif user["role"] == "customer":
            self.buildCustomerPages()
        else:
            self.buildGuestPages()

    def buildSidebar(self):
        bar=QFrame()
        bar.setObjectName("sidebar")
        bar.setFixedWidth(240)
        layout=QVBoxLayout(bar)
        layout.setContentsMargins(0, 28, 0, 22)
        layout.setSpacing(0)

        logo=QLabel()
        logo.setPixmap(theme.logoPixmap(84))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo)
        layout.addSpacing(20)

        who=QHBoxLayout()
        who.setContentsMargins(22, 0, 22, 0)
        avatar=QLabel(self.user["name"][:1].upper())
        avatar.setObjectName("avatar")
        avatar.setFixedSize(40, 40)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        names=QVBoxLayout()
        names.setSpacing(1)
        name=QLabel(self.user["name"])
        name.setObjectName("sideName")
        role=QLabel({"admin": "ADMINISTRATOR", "customer": "CUSTOMER"}.get(self.user["role"], "GUEST"))
        role.setObjectName("sideRole")
        names.addWidget(name)
        names.addWidget(role)
        who.addWidget(avatar)
        who.addSpacing(10)
        who.addLayout(names, 1)
        layout.addLayout(who)

        layout.addSpacing(22)
        line=QFrame()
        line.setObjectName("sideLine")
        layout.addWidget(line)
        layout.addSpacing(12)

        self.navLayout=QVBoxLayout()          
        self.navLayout.setSpacing(2)
        layout.addLayout(self.navLayout)
        layout.addStretch()

        if self.user["role"] == "guest":
            logout=QPushButton("Login / Register")
            logout.setObjectName("primary")
            logout.clicked.connect(self.loginRequested.emit)
        else:
            logout=QPushButton("Log out")
            logout.setObjectName("logout")
            logout.clicked.connect(self.logoutRequested.emit)
        logout.setCursor(Qt.CursorShape.PointingHandCursor)
        box=QHBoxLayout()
        box.setContentsMargins(22, 0, 22, 0)
        box.addWidget(logout)
        layout.addLayout(box)

        self.navGroup=QButtonGroup(self)
        self.navGroup.setExclusive(True)
        return bar

    def addPage(self, key, buttonText, widget):
        self.pages[key]=widget
        self.stack.addWidget(widget)

        button=QPushButton(buttonText)
        button.setObjectName("nav")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda: self.goTo(key))
        self.navGroup.addButton(button)
        self.navLayout.addWidget(button)
        self.navButtons[key]=button

    def goTo(self, key):
        page=self.pages[key]
        self.navButtons[key].setChecked(True)
        self.stack.setCurrentWidget(page)
        page.refresh()

    def buildGuestPages(self):
        from catalogue import CataloguePage
        self.catalogue=CataloguePage(self.user)
        self.addPage("catalogue", "Browse Products", self.catalogue)
        self.catalogue.loginNeeded.connect(self.loginRequested.emit)
        for text in ("My Cart", "Checkout", "Track Order", "Return Request"):
            button=QPushButton(text)
            button.setObjectName("nav")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(self.loginRequested.emit)
            self.navLayout.addWidget(button)
        self.goTo("catalogue")

    def buildCustomerPages(self):
        from cart import CartPage
        from catalogue import CataloguePage
        from checkout import CheckoutPage
        from return_request import ReturnRequestPage
        from tracking import TrackingPage

        self.catalogue=CataloguePage(self.user)
        self.cart=CartPage(self.user)
        self.checkout=CheckoutPage(self.user)
        self.tracking=TrackingPage(self.user)
        self.returns=ReturnRequestPage(self.user)

        self.addPage("catalogue", "Browse Products", self.catalogue)
        self.addPage("cart", "My Cart", self.cart)
        self.addPage("checkout", "Checkout", self.checkout)
        self.addPage("tracking", "Track Order", self.tracking)
        self.addPage("returns", "Return Request", self.returns)

        self.cart.checkoutRequested.connect(lambda: self.goTo("checkout"))
        self.checkout.trackRequested.connect(self.showTrackingFor)
        self.tracking.returnRequested.connect(self.showReturnFor)

        self.goTo("catalogue")

    def showTrackingFor(self, orderId):
        self.goTo("tracking")
        self.tracking.showOrder(orderId)

    def showReturnFor(self, orderId):
        self.goTo("returns")
        self.returns.loadOrder(orderId)

    def buildAdminPages(self):
        from admin_orders import OrderManagementPage
        from admin_products import ProductManagementPage
        from admin_returns import ReturnProcessingPage
        from admin_sales import SalesReportPage

        self.addPage("orders", "Order Management", OrderManagementPage(self.user))
        self.addPage("products", "Product Management", ProductManagementPage(self.user))
        self.addPage("returns", "Return Processing", ReturnProcessingPage(self.user))
        self.addPage("sales", "Sales Report", SalesReportPage(self.user))
        self.goTo("orders")
