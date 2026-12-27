from PyQt6.QtCore import QTimer, Qt, pyqtSignal
from PyQt6.QtWidgets import (QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QScrollArea, QSpinBox,
                             QVBoxLayout, QWidget)

import db
import theme

CARD_WIDTH=272
GAP=16


class ProductCard(QFrame):

    def __init__(self, product, variants, onAdd):
        super().__init__()
        self.setObjectName("productCard")
        self.setFixedWidth(CARD_WIDTH)
        self.product=product
        self.variants=variants
        self.onAdd=onAdd             

        layout=QVBoxLayout(self)
        layout.setContentsMargins(12,12,12,14)
        layout.setSpacing(7)

        picture=QLabel()
        picture.setPixmap(theme.productPixmap(product["ProductID"], product["ProductName"],
                                               product["CategoryName"], CARD_WIDTH - 26, 190))
        layout.addWidget(picture)

        top=QHBoxLayout()
        category=QLabel(product["CategoryName"].upper())
        category.setObjectName("category")
        top.addWidget(category)
        top.addStretch()
        layout.addLayout(top)

        name=QLabel(product["ProductName"])
        name.setObjectName("cardName")
        name.setWordWrap(True)
        name.setFixedHeight(40)
        name.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.addWidget(name)

        description=(product["Description"] or "")
        if len(description) > 78:
            description=description[:75].rstrip() + "..."
        about=QLabel(description)
        about.setObjectName("muted")
        about.setWordWrap(True)
        about.setFixedHeight(50)
        about.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.addWidget(about)

        price=QLabel(theme.money(product["Price"]))
        price.setObjectName("price")
        layout.addWidget(price)

        row=QHBoxLayout()
        row.setSpacing(8)
        self.sizeBox=QComboBox()
        firstInStock=None
        for index, v in enumerate(variants):
            stock=v["StockQuantity"]
            if stock > 0:
                self.sizeBox.addItem(f"{v['Size']}  -  {stock} left")
                if firstInStock is None:
                    firstInStock=index
            else:
                self.sizeBox.addItem(f"{v['Size']}  -  sold out")
                self.sizeBox.model().item(index).setEnabled(False)
        self.qty=QSpinBox()
        self.qty.setMinimum(1)
        self.qty.setFixedWidth(92)
        row.addWidget(self.sizeBox, 1)
        row.addWidget(self.qty)
        layout.addLayout(row)

        self.addCartButton=QPushButton("Add to Cart")
        self.addCartButton.setObjectName("primary")
        self.addCartButton.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self.addCartButton)

        if firstInStock is None:                  
            self.sizeBox.setEnabled(False)
            self.qty.setEnabled(False)
            self.addCartButton.setText("Sold out")
            self.addCartButton.setEnabled(False)
        else:
            self.sizeBox.setCurrentIndex(firstInStock)
            self.updateMaxQuantity()
            self.sizeBox.currentIndexChanged.connect(self.updateMaxQuantity)
            self.addCartButton.clicked.connect(self.addClicked)

    def updateMaxQuantity(self):
        stock=self.variants[self.sizeBox.currentIndex()]["StockQuantity"]
        self.qty.setMaximum(max(1, stock))

    def addClicked(self):
        variant=self.variants[self.sizeBox.currentIndex()]
        self.onAdd(self.product, variant, self.qty.value())


class CataloguePage(QWidget):
    cartChanged=pyqtSignal()          
    loginNeeded=pyqtSignal()          

    def __init__(self, user):
        super().__init__()
        self.setObjectName("page")
        self.user=user
        self.cards=[]
        self.columns=0

        layout=QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 20)
        layout.setSpacing(14)
        layout.addWidget(theme.PageHeader("Browse Products",
                                          "Little details. Beautiful impressions."))

        bar=theme.Card(padding=14)
        barRow=QHBoxLayout()
        barRow.setSpacing(10)
        self.search=QLineEdit()
        self.search.setPlaceholderText("Search by name, e.g. abaya, hijab, kimono ...")
        self.searchButton=QPushButton("Search")
        self.searchButton.setObjectName("dark")
        self.searchButton.setCursor(Qt.CursorShape.PointingHandCursor)
        self.countLabel=QLabel("")
        self.countLabel.setObjectName("muted")
        barRow.addWidget(self.search, 1)
        barRow.addWidget(self.searchButton)
        bar.body.addLayout(barRow)
        layout.addWidget(bar)

        banner=QFrame()
        banner.setObjectName("banner")
        bannerRow=QHBoxLayout(banner)
        bannerRow.setContentsMargins(18,9,18,9)
        left=QLabel("Chic, Modest & Timeless Abayas")
        left.setObjectName("bannerText")
        right=QLabel("Make-to-order abayas need a 25% advance payment")
        right.setObjectName("bannerSmall")
        bannerRow.addWidget(left)
        bannerRow.addStretch()
        bannerRow.addWidget(right)
        layout.addWidget(banner)

        self.message=QLabel("")
        layout.addWidget(self.message)

        self.scroll=QScrollArea()
        self.scroll.setWidgetResizable(True)
        holder=QWidget()
        holder.setObjectName("page")
        self.grid=QGridLayout(holder)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(GAP)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.scroll.setWidget(holder)
        layout.addWidget(self.scroll, 1)

        layout.addWidget(self.countLabel)

        self.searchButton.clicked.connect(self.loadProducts)
        self.search.returnPressed.connect(self.loadProducts)

    def refresh(self):
        self.message.clear()
        self.loadProducts()

    def loadProducts(self):
        text="%" + self.search.text().strip() + "%"
        sql=("SELECT p.ProductID, p.ProductName, p.Description, p.Price, c.CategoryName "
               "FROM PRODUCT p JOIN CATEGORY c ON c.CategoryID = p.CategoryID "
               "WHERE p.IsActive = 1 AND p.ProductName LIKE ?")
        params=[text]
        sql+=" ORDER BY c.CategoryID, p.ProductName"

        try:
            products=db.fetchAll(sql, tuple(params))
            variants=db.fetchAll(
                "SELECT v.VariantID, v.ProductID, v.Size, v.StockQuantity "
                "FROM PRODUCT_VARIANT v ORDER BY v.VariantID")
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        sizesOf={}
        for v in variants:
            sizesOf.setdefault(v["ProductID"], []).append(v)

        for card in self.cards:
            card.setParent(None)
            card.deleteLater()
        self.cards=[]
        for product in products:
            sizes=sizesOf.get(product["ProductID"], [])
            if sizes:
                self.cards.append(ProductCard(product, sizes, self.addToCart))

        self.columns=0
        self.placeCards()
        self.countLabel.setText(f"{len(self.cards)} product(s) found")

    def placeCards(self):
        width=self.scroll.viewport().width()
        columns=max(1, (width + GAP) // (CARD_WIDTH + GAP))
        if columns == self.columns:
            return
        self.columns=columns
        while self.grid.count():                     
            self.grid.takeAt(0)
        for i, card in enumerate(self.cards):
            self.grid.addWidget(card, i // columns, i % columns)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(0, self.placeCards)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self.placeCards)

    def addToCart(self, product, variant, quantity):
        if self.user["role"] == "guest":              
            theme.setMessage(self.message, "Please log in or register to add items to your cart.", ok=False)
            self.loginNeeded.emit()
            return
        try:
            cartId=db.getCartId(self.user["id"])
            inCart=db.fetchOne("SELECT Quantity FROM CART_ITEM WHERE CartID = ? AND VariantID = ?",
                                   (cartId, variant["VariantID"]))
            already=inCart["Quantity"] if inCart else 0
            stock=db.fetchOne("SELECT StockQuantity FROM PRODUCT_VARIANT WHERE VariantID = ?",
                                 (variant["VariantID"],))["StockQuantity"]

            if already + quantity > stock:
                raise db.AppError(f"Only {stock} in stock for this size "
                                  f"({already} already in your cart).")
            if inCart:
                db.execute("UPDATE CART_ITEM SET Quantity = Quantity + ? "
                           "WHERE CartID = ? AND VariantID = ?",
                           (quantity, cartId, variant["VariantID"]))
            else:
                db.execute("INSERT INTO CART_ITEM (CartID, VariantID, AddedAt, Quantity) "
                           "VALUES (?, ?, ?, ?)",
                           (cartId, variant["VariantID"], db.now(), quantity))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        theme.setMessage(self.message,
                          f"Added {quantity} x {product['ProductName']} "
                          f"({theme.sizeText(variant['Size'])}) to your cart.", ok=True)
        QTimer.singleShot(4000, self.message.clear)
        self.cartChanged.emit()
