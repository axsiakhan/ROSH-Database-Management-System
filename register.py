import re

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QButtonGroup, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                             QRadioButton, QVBoxLayout, QWidget)

import db
import theme


class RegisterForm(QWidget):
    registered=pyqtSignal(str, str)  
    wantsLogin=pyqtSignal()        

    def __init__(self):
        super().__init__()
        layout=QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        title=QLabel("Welcome to ROSH!")
        title.setObjectName("title")
        subtitle=QLabel("Create your account to start shopping.")
        subtitle.setObjectName("subtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(10)

        self.fullName=QLineEdit()
        self.fullName.setPlaceholderText("Sara Ahmed")
        self.email=QLineEdit()
        self.email.setPlaceholderText("sara.ahmed@mail.com")
        self.phone=QLineEdit()
        self.phone.setPlaceholderText("0300-1234567")
        self.password=QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText("At least 6 characters")
        self.confirm=QLineEdit()
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm.setPlaceholderText("Type the password again")

        layout.addWidget(theme.fieldLabel("I am a"))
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

        self.code=QLineEdit()
        self.code.setEchoMode(QLineEdit.EchoMode.Password)
        self.code.setPlaceholderText("Ask the shop owner for the code")
        self.codeLabel=theme.fieldLabel("Admin access code")
        self.phoneLabel=theme.fieldLabel("Phone")

        for label, box in [(theme.fieldLabel("Full name"), self.fullName),(theme.fieldLabel("Email"), self.email),(self.phoneLabel, self.phone),(theme.fieldLabel("Password"), self.password),(theme.fieldLabel("Confirm password"), self.confirm),(self.codeLabel, self.code)]:
            layout.addWidget(label)
            layout.addWidget(box)
        self.adminRadio.toggled.connect(self.roleChanged)
        self.roleChanged()

        layout.addSpacing(8)
        self.registerButton=QPushButton("Register")
        self.registerButton.setObjectName("primary")
        self.registerButton.setMinimumHeight(42)
        self.registerButton.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self.registerButton)

        self.message=QLabel("")
        layout.addWidget(self.message)
        layout.addStretch()

        bottom=QHBoxLayout()
        have=QLabel("Already have an account?")
        have.setObjectName("muted")
        back=QPushButton("Back to login")
        back.setObjectName("link")
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        bottom.addStretch()
        bottom.addWidget(have)
        bottom.addWidget(back)
        bottom.addStretch()
        layout.addLayout(bottom)

        self.registerButton.clicked.connect(self.doRegister)
        self.confirm.returnPressed.connect(self.doRegister)
        back.clicked.connect(self.wantsLogin.emit)

    def roleChanged(self):
        isAdmin=self.adminRadio.isChecked()
        self.code.setVisible(isAdmin)
        self.codeLabel.setVisible(isAdmin)
        self.phone.setVisible(not isAdmin)
        self.phoneLabel.setVisible(not isAdmin)

    def clear(self):
        for box in (self.fullName, self.email, self.phone, self.password, self.confirm, self.code):
            box.clear()
        self.message.clear()

    def doRegister(self):
        name=self.fullName.text().strip()
        email=self.email.text().strip()
        phone=self.phone.text().strip()
        password=self.password.text()
        confirm=self.confirm.text()

        isAdmin=self.adminRadio.isChecked()

        problem=None
        if not name or not email or not password or (not isAdmin and not phone):
            problem="Please fill in every field."
        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            problem="That email address does not look right."
        elif not isAdmin and not re.match(r"^[0-9+\-\s]{10,20}$", phone):
            problem="Phone number should be digits only, e.g. 0300-1234567."
        elif len(password) < 6:
            problem="Password must be at least 6 characters."
        elif password != confirm:
            problem="The two passwords do not match."
        elif isAdmin and self.code.text().strip() != db.ADMIN_ACCESS_CODE:
            problem="Wrong admin access code."
        if problem:
            theme.setMessage(self.message, problem, ok=False)
            return

        try:
            if isAdmin:
                with db.transaction() as tx:
                    if tx.fetchOne("SELECT 1 AS X FROM ADMIN WHERE Email = ?", (email,)):
                        raise db.AppError("That email is already registered. Please log in instead.")
                    tx.insert("INSERT INTO ADMIN (FullName, Email, PasswordHash) VALUES (?, ?, ?)",
                              (name, email, db.hashPassword(password)))
                self.registered.emit(email, "admin")
                self.clear()
                return
            db.fetchOne(
                "SET NOCOUNT ON; "
                "DECLARE @NewCustomerID INT; "
                "EXEC dbo.sp_RegisterCustomer @FullName = ?, @Email = ?, @Phone = ?, "
                "     @PasswordHash = ?, @CustomerID = @NewCustomerID OUTPUT; "
                "SELECT @NewCustomerID AS CustomerID;",
                (name, email, phone, db.hashPassword(password)))
        except Exception as error:
            theme.setMessage(self.message, db.friendlyError(error), ok=False)
            return

        self.registered.emit(email, "customer")
        self.clear()
