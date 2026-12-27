from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QButtonGroup, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QRadioButton, QVBoxLayout, QWidget)

import db
import theme


class LoginForm(QWidget):
    loggedIn=pyqtSignal(dict)       
    wantsRegister=pyqtSignal()    

    def __init__(self):
        super().__init__()
        layout=QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addStretch(1)              

        title=QLabel("Welcome back")
        title.setObjectName("title")
        subtitle=QLabel("Log in to manage your orders, cart and returns.")
        subtitle.setObjectName("subtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(14)

        self.email=QLineEdit()
        self.email.setPlaceholderText("you@example.com")
        self.password=QLineEdit()
        self.password.setPlaceholderText("Your password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(theme.fieldLabel("Email"))
        layout.addWidget(self.email)
        layout.addWidget(theme.fieldLabel("Password"))
        layout.addWidget(self.password)

        layout.addSpacing(4)
        layout.addWidget(theme.fieldLabel("Login as"))
        roleRow=QHBoxLayout()
        self.customerRadio=QRadioButton("Customer")
        self.adminRadio=QRadioButton("Administrator")
        self.customerRadio.setChecked(True)
        group=QButtonGroup(self)
        group.addButton(self.customerRadio)
        group.addButton(self.adminRadio)
        roleRow.addWidget(self.customerRadio)
        roleRow.addSpacing(18)
        roleRow.addWidget(self.adminRadio)
        roleRow.addStretch()
        layout.addLayout(roleRow)

        layout.addSpacing(10)
        self.loginButton=QPushButton("Login")
        self.loginButton.setObjectName("primary")
        self.loginButton.setMinimumHeight(42)
        self.loginButton.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self.loginButton)

        self.message=QLabel("")
        layout.addWidget(self.message)

        layout.addStretch()
        bottom=QHBoxLayout()
        newHere=QLabel("New to Rosh?")
        newHere.setObjectName("muted")
        registerLink=QPushButton("Create an account")
        registerLink.setObjectName("link")
        registerLink.setCursor(Qt.CursorShape.PointingHandCursor)
        bottom.addStretch()
        bottom.addWidget(newHere)
        bottom.addWidget(registerLink)
        bottom.addStretch()
        layout.addLayout(bottom)

        self.loginButton.clicked.connect(self.doLogin)
        self.password.returnPressed.connect(self.doLogin)
        self.email.returnPressed.connect(self.doLogin)
        registerLink.clicked.connect(self.wantsRegister.emit)

    def showRegistered(self, email, role="customer"):
        self.email.setText(email)
        self.password.clear()
        (self.adminRadio if role == "admin" else self.customerRadio).setChecked(True)
        theme.setMessage(self.message, "Account created. Please log in.", ok=True)

    def reset(self):
        self.password.clear()
        self.message.clear()

    def doLogin(self):
        email=self.email.text().strip()
        password=self.password.text()
        if not email or not password:
            theme.setMessage(self.message, "Please enter your email and password.", ok=False)
            return

        passwordHash=db.hashPassword(password)
        try:
            if self.adminRadio.isChecked():
                role="admin"
                row=db.fetchOne(
                    "SELECT AdminID AS UserID, FullName, Email FROM ADMIN "
                    "WHERE Email = ? AND PasswordHash = ?", (email, passwordHash))
            else:
                role="customer"
                row=db.fetchOne(
                    "SELECT CustomerID AS UserID, FullName, Email FROM CUSTOMER "
                    "WHERE Email = ? AND PasswordHash = ?", (email, passwordHash))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        if row is None:
            theme.setMessage(self.message,"Wrong email or password (check the 'Login as' choice too).",ok=False)
            return

        user={"role": role, "id": row["UserID"],"name": row["FullName"], "email": row["Email"]}
        label="Administrator" if role == "admin" else "Customer"
        theme.setMessage(self.message, f"Welcome, {user['name']} ({label}).", ok=True)
        self.loggedIn.emit(user)
