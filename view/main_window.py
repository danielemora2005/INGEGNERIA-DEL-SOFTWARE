"""Finestra principale: sidebar di navigazione a sinistra + contenuto (login o dashboard del ruolo)."""
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QHBoxLayout, QMainWindow, QStackedWidget, QWidget

from gestione import GestoreBackup, GestoreUtenti
from sistema_produzione.utente import Ruolo
from view.login_view import LoginView
from view.admin_view import AdminView
from view.segretaria_view import SegretariaView
from view.operatore_view import OperatoreView
from view.sidebar import Sidebar

VISTE = {Ruolo.ADMIN.value: AdminView, Ruolo.SEGRETARIA.value: SegretariaView, Ruolo.OPERATORE.value: OperatoreView}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MES / ERP Produzione")
        self.resize(1200, 760)
        self.setMinimumSize(1000, 640)

        self.sidebar = Sidebar()
        self.sidebar.pagina_scelta.connect(self.vai_a_pagina)
        self.sidebar.logout_richiesto.connect(self.logout)
        self.sidebar.hide()  # visibile solo dopo il login

        self.stack = QStackedWidget()
        self.login = LoginView()
        self.login.login_ok.connect(self.apri_dashboard)
        self.stack.addWidget(self.login)
        self.vista = None

        centro = QWidget()
        lay = QHBoxLayout(centro)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self.sidebar)
        lay.addWidget(self.stack, 1)
        self.setCentralWidget(centro)

        # Attore "Tempo" (UC EsecuzioneBackup): controllo ogni 30 s se è scaduto il backup delle 23:00
        self.timer_backup = QTimer(self)
        self.timer_backup.timeout.connect(GestoreBackup.controlla_e_esegui)
        self.timer_backup.start(30_000)
        GestoreBackup.controlla_e_esegui()

        # contatori accanto alle voci del menu (es. avvisi non letti)
        self.timer_badge = QTimer(self)
        self.timer_badge.timeout.connect(self.aggiorna_badge)
        self.timer_badge.start(1000)

    # ---------- navigazione ----------
    def apri_dashboard(self, utente):
        self.vista = VISTE[utente.ruolo]()
        self.stack.addWidget(self.vista)
        self.stack.setCurrentWidget(self.vista)
        self.sidebar.imposta_voci(self.vista.VOCI)
        self.sidebar.imposta_utente(utente)
        self.sidebar.show()
        self.vai_a_pagina(0)
        self.setWindowTitle(f"MES / ERP - {utente.nome_completo} ({utente.ruolo})")

    def vai_a_pagina(self, indice):
        if self.vista is not None:
            self.sidebar.seleziona(indice)
            self.vista.mostra(indice)
            self.aggiorna_badge()

    def aggiorna_badge(self):
        if self.vista is not None:
            for indice, numero in self.vista.badge().items():
                self.sidebar.imposta_badge(indice, numero)

    def logout(self):
        GestoreUtenti.logout()
        if self.vista is not None:
            self.stack.removeWidget(self.vista)
            self.vista.deleteLater()
            self.vista = None
        self.stack.setCurrentWidget(self.login)
        self.sidebar.hide()
        self.setWindowTitle("MES / ERP Produzione")
