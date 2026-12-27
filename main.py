import sys

from PyQt6.QtWidgets import QApplication

import db
import photos
import theme
from auth_window import AuthWindow
from main_window import MainWindow

GUEST={"role": "guest", "id": None, "name": "Guest", "email": ""}


class RoshApp:
    def __init__(self):
        self.app=QApplication(sys.argv)
        theme.applyTheme(self.app)
        photos.ensurePhotos()                    
        self.main=None
        self.startSession(GUEST)

    def startSession(self, user):
        db.useRole(user["role"])                  
        old=self.main
        self.main=MainWindow(user)
        self.main.loginRequested.connect(self.openLogin)
        self.main.logoutRequested.connect(lambda: self.startSession(GUEST))
        if old is not None:
            self.main.resize(old.size())
        self.main.show()
        if old is not None:
            old.close()

    def openLogin(self):
        dialog=AuthWindow(self.main)
        dialog.exec()
        if dialog.user:                            
            self.startSession(dialog.user)

    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    RoshApp().run()
