from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (QDialog, QFrame, QHBoxLayout, QLabel, QStackedWidget,
                             QVBoxLayout, QWidget)

import theme
from login import LoginForm
from register import RegisterForm


class AuthWindow(QDialog):
    def __init__(self, parent=None, startOnRegister=False):
        super().__init__(parent)
        self.user=None                   
        self.setObjectName("page")
        self.setWindowTitle("ROSH - Login / Register")
        self.setWindowIcon(QIcon(theme.ASSETS + "/logo.png"))
        self.resize(1020, 760)
        self.setMinimumSize(900, 700)

        root=QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self.buildBrandPanel())
        root.addWidget(self.buildFormArea(), 1)
        if startOnRegister:
            self.stack.setCurrentIndex(1)

   
    def buildBrandPanel(self):
        panel=QFrame()
        panel.setObjectName("brandPanel")
        panel.setFixedWidth(400)
        layout=QVBoxLayout(panel)
        layout.setContentsMargins(44, 50, 44, 40)
        layout.setSpacing(0)

        layout.addStretch(2)
        logo=QLabel()
        logo.setPixmap(theme.logoPixmap(190))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo)
        layout.addSpacing(22)

        line=QFrame()
        line.setObjectName("goldLine")
        line.setFixedWidth(46)
        layout.addWidget(line, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addSpacing(18)

        
        tagline=QLabel("Chic, Modest &\nTimeless Abayas")
        tagline.setObjectName("brandTagline")
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(tagline)
        layout.addSpacing(10)

        text=QLabel("Order fulfilment, inventory,\ndelivery and returns management")
        text.setObjectName("brandText")
        text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(text)

        layout.addStretch(3)
        cats=QLabel("ABAYAS  ·  KIMONOS  ·  HIJABS  ·  NIQABS\nPRAYER & UMRAH  ·  KIDS  ·  ACCESSORIES")
        cats.setObjectName("brandSmall")
        cats.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(cats)
        return panel

    def buildFormArea(self):
        area=QWidget()
        area.setObjectName("page")
        outer=QHBoxLayout(area)
        outer.setContentsMargins(30, 30, 30, 30)

        card=theme.Card(padding=40)
        card.setFixedWidth(460)
        self.loginForm=LoginForm()
        self.registerForm=RegisterForm()
        self.stack=QStackedWidget()
        self.stack.addWidget(self.loginForm)       
        self.stack.addWidget(self.registerForm)    
        card.body.addWidget(self.stack)

        outer.addStretch()
        outer.addWidget(card)
        outer.addStretch()

       
        self.loginForm.wantsRegister.connect(lambda: self.stack.setCurrentIndex(1))
        self.registerForm.wantsLogin.connect(lambda: self.stack.setCurrentIndex(0))
        self.registerForm.registered.connect(self.afterRegister)
        self.loginForm.loggedIn.connect(self.loginDone)
        return area

    def afterRegister(self, email, role):
        self.stack.setCurrentIndex(0)
        self.loginForm.showRegistered(email, role)

    def loginDone(self, user):
        self.user=user
        self.accept()                      
