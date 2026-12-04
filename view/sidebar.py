"""Barra laterale di navigazione (a sinistra): logo, voci di menu, utente e logout."""
from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget)

from view.icone import icona_nav, pixmap


class Sidebar(QFrame):
    pagina_scelta = pyqtSignal(int)
    logout_richiesto = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(250)
        self._voci, self._bottoni = [], []
        self._gruppo = QButtonGroup(self)
        self._gruppo.setExclusive(True)

        # --- logo ---
        logo = QLabel()
        logo.setPixmap(pixmap("fabbrica", "#ffffff", 34))
        titolo = QLabel("MES/ERP")
        titolo.setObjectName("sidebarTitolo")
        sotto = QLabel("Produzione metalmeccanica")
        sotto.setObjectName("sidebarSotto")
        testi = QVBoxLayout()
        testi.setSpacing(0)
        testi.addWidget(titolo)
        testi.addWidget(sotto)
        riga_logo = QHBoxLayout()
        riga_logo.setSpacing(10)
        riga_logo.addWidget(logo)
        riga_logo.addLayout(testi)
        riga_logo.addStretch()

        # --- voci (riempite da imposta_voci) ---
        self._box_voci = QVBoxLayout()
        self._box_voci.setSpacing(6)

        # --- utente + logout ---
        self.avatar = QLabel()
        self.avatar.setObjectName("avatar")
        self.avatar.setFixedSize(38, 38)
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_nome = QLabel()
        self.lbl_nome.setObjectName("sidebarNome")
        self.lbl_ruolo = QLabel()
        self.lbl_ruolo.setObjectName("sidebarSotto")
        dati = QVBoxLayout()
        dati.setSpacing(0)
        dati.addWidget(self.lbl_nome)
        dati.addWidget(self.lbl_ruolo)
        riga_utente = QHBoxLayout()
        riga_utente.setSpacing(10)
        riga_utente.addWidget(self.avatar)
        riga_utente.addLayout(dati)
        riga_utente.addStretch()

        esci = QPushButton("  Logout")
        esci.setObjectName("nav")
        esci.setIcon(icona_nav("logout"))
        esci.setIconSize(QSize(20, 20))
        esci.setCursor(Qt.CursorShape.PointingHandCursor)
        esci.clicked.connect(self.logout_richiesto)

        separatore = QFrame()
        separatore.setObjectName("sidebarLinea")
        separatore.setFixedHeight(1)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 20, 14, 16)
        lay.setSpacing(0)
        lay.addLayout(riga_logo)
        lay.addSpacing(26)
        lay.addLayout(self._box_voci)
        lay.addStretch()
        lay.addWidget(separatore)
        lay.addSpacing(12)
        lay.addLayout(riga_utente)
        lay.addSpacing(8)
        lay.addWidget(esci)

    # ---------- API ----------
    def imposta_voci(self, voci):
        """voci: lista di (titolo, nome_icona)."""
        for b in self._bottoni:  # rimozione immediata: deleteLater da solo lascia il widget nel layout
            self._gruppo.removeButton(b)
            self._box_voci.removeWidget(b)
            b.setParent(None)
            b.deleteLater()
        self._bottoni, self._voci = [], list(voci)
        for i, (titolo, icona) in enumerate(self._voci):
            b = QPushButton("  " + titolo)
            b.setObjectName("nav")
            b.setCheckable(True)
            b.setIcon(icona_nav(icona))
            b.setIconSize(QSize(20, 20))
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=i: self.pagina_scelta.emit(k))
            self._gruppo.addButton(b, i)
            self._box_voci.addWidget(b)
            self._bottoni.append(b)

    def seleziona(self, indice):
        if 0 <= indice < len(self._bottoni):
            self._bottoni[indice].setChecked(True)

    def imposta_badge(self, indice, numero):
        """Aggiunge un contatore alla voce (es. avvisi non letti)."""
        if 0 <= indice < len(self._bottoni):
            base = "  " + self._voci[indice][0]
            self._bottoni[indice].setText(f"{base}   ●  {numero}" if numero else base)

    def imposta_utente(self, utente):
        self.avatar.setText((utente.nome[:1] + utente.cognome[:1]).upper())
        self.lbl_nome.setText(utente.nome_completo)
        self.lbl_ruolo.setText(utente.ruolo.capitalize())
