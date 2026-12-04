"""UC AccessoProfiloUtente: schermata di login con e-mail e password."""
from PyQt6.QtCore import pyqtSignal, Qt
from gestione import GestoreUtenti
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget


class LoginView(QWidget):
    login_ok = pyqtSignal(object)

    def __init__(self):
        super().__init__()

        logo = QLabel("⚙")
        logo.setObjectName("loginLogo")
        titolo = QLabel("MES / ERP Produzione")
        titolo.setObjectName("loginTitolo")
        sotto = QLabel("Accedi con le tue credenziali per continuare")
        sotto.setObjectName("loginSotto")
        for w in (logo, titolo, sotto):
            w.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.email, self.password = QLineEdit(), QLineEdit()
        self.email.setPlaceholderText("nome@azienda.it")
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.errore = QLabel()
        self.errore.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.errore.setStyleSheet("color: #b91c1c; font-weight: 600;")
        btn = QPushButton("Accedi")
        btn.setProperty("variante", "primario")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(38)
        btn.clicked.connect(self.accedi)
        self.email.returnPressed.connect(self.password.setFocus)
        self.password.returnPressed.connect(self.accedi)

        card = QFrame()
        card.setObjectName("loginCard")
        card.setFixedWidth(400)
        c = QVBoxLayout(card)
        c.setContentsMargins(32, 28, 32, 28)
        c.setSpacing(10)
        c.addWidget(logo)
        c.addWidget(titolo)
        c.addWidget(sotto)
        c.addSpacing(10)
        c.addWidget(QLabel("E-mail"))
        c.addWidget(self.email)
        c.addWidget(QLabel("Password"))
        c.addWidget(self.password)
        c.addSpacing(6)
        c.addWidget(btn)
        c.addWidget(self.errore)

        riga = QHBoxLayout()
        riga.addStretch()
        riga.addWidget(card)
        riga.addStretch()
        lay = QVBoxLayout(self)
        lay.addStretch()
        lay.addLayout(riga)
        lay.addStretch()

    def accedi(self):
        if not GestoreUtenti.login(self.email.text(), self.password.text()):  # sequenza alternativa A1
            self.errore.setText("Credenziali errate")
            self.password.selectAll()
            self.password.setFocus()
            return
        self.errore.clear()
        self.password.clear()
        self.login_ok.emit(GestoreUtenti.user_session)
