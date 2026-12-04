"""Tema grafico dell'applicazione (foglio di stile Qt + colori degli stati).

Tutto l'aspetto è concentrato qui: le View non contengono colori sparsi,
tranne gli accenti delle schede-riepilogo passati a `Card`.
"""
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

# testo -> (sfondo, colore testo): usato per colorare gli stati nelle tabelle e nei chip
STATI = {
    "Da Iniziare": ("#e0e7ff", "#3730a3"),
    "In Lavorazione": ("#fef3c7", "#92400e"),
    "Completato": ("#dcfce7", "#166534"),
    "Disponibile": ("#dcfce7", "#166534"),
    "Occupato": ("#fee2e2", "#991b1b"),
    "In Manutenzione": ("#fef3c7", "#92400e"),
    "In Stock": ("#dcfce7", "#166534"),
    "Sottoscorta": ("#fef3c7", "#92400e"),
    "Esaurito": ("#fee2e2", "#991b1b"),
    "ok": ("#dcfce7", "#166534"),
    "errore": ("#fee2e2", "#991b1b"),
    "amministratore": ("#ede9fe", "#5b21b6"),
    "segretaria": ("#dbeafe", "#1e40af"),
    "operatore": ("#ccfbf1", "#115e59"),
}

STILE = """
QWidget { font-family: "Segoe UI", "Inter", "Helvetica Neue", "DejaVu Sans", Arial, sans-serif;
          font-size: 13px; color: #0f172a; }
QMainWindow, QDialog { background: #f1f5f9; }
QDialog, QMessageBox { background: white; }

QTabWidget::pane { border: 1px solid #e2e8f0; border-radius: 10px; background: white; top: -1px; }
QTabBar::tab { background: transparent; padding: 10px 18px; margin-right: 4px; color: #64748b;
               border: none; border-bottom: 3px solid transparent; font-weight: 600; }
QTabBar::tab:selected { color: #2563eb; border-bottom: 3px solid #2563eb; }
QTabBar::tab:hover:!selected { color: #0f172a; }

QTableWidget { background: white; alternate-background-color: #f8fafc; border: 1px solid #e2e8f0;
               border-radius: 8px; gridline-color: transparent;
               selection-background-color: #dbeafe; selection-color: #0f172a; }
QTableWidget::item { padding: 2px 8px; border: none; }
QHeaderView::section { background: #f1f5f9; color: #475569; font-weight: 700; padding: 9px 8px;
                       border: none; border-bottom: 1px solid #e2e8f0; }
QTableCornerButton::section { background: #f1f5f9; border: none; }

QPushButton { background: white; border: 1px solid #cbd5e1; border-radius: 8px;
              padding: 8px 16px; font-weight: 600; }
QPushButton:hover { background: #f1f5f9; }
QPushButton:pressed { background: #e2e8f0; }
QPushButton[variante="primario"] { background: #2563eb; color: white; border: 1px solid #2563eb; }
QPushButton[variante="primario"]:hover { background: #1d4ed8; }
QPushButton[variante="pericolo"] { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; }
QPushButton[variante="pericolo"]:hover { background: #fee2e2; }
QPushButton[variante="header"] { background: rgba(255,255,255,0.10); color: white;
                                 border: 1px solid rgba(255,255,255,0.30); }
QPushButton[variante="header"]:hover { background: rgba(255,255,255,0.22); }

QLineEdit { border: 1px solid #cbd5e1; border-radius: 8px; padding: 8px 10px; background: white;
            selection-background-color: #bfdbfe; }
QLineEdit:focus { border: 1px solid #2563eb; }

QFrame#header { background: #0f172a; }
QFrame#header QLabel { color: white; }
QLabel#appTitolo { font-size: 16px; font-weight: 700; }

QFrame#card { background: white; border: 1px solid #e2e8f0; border-radius: 12px; }
QLabel#cardTitolo { color: #64748b; font-size: 12px; font-weight: 600; }
QLabel#cardValore { font-size: 28px; font-weight: 700; }

QLabel#sezione { font-size: 14px; font-weight: 700; padding-top: 4px; }
QLabel#nota { color: #64748b; }

QFrame#loginCard { background: white; border: 1px solid #e2e8f0; border-radius: 16px; }
QLabel#loginTitolo { font-size: 24px; font-weight: 800; }
QLabel#loginSotto { color: #64748b; }
QLabel#loginLogo { font-size: 38px; }

QFrame#sidebar { background: #13224a; }
QLabel#sidebarTitolo { color: white; font-size: 20px; font-weight: 800; }
QLabel#sidebarSotto { color: #9fb0d0; font-size: 11px; }
QLabel#sidebarNome { color: white; font-weight: 700; }
QFrame#sidebarLinea { background: rgba(255,255,255,0.12); }
QLabel#avatar { background: #2563eb; color: white; border-radius: 19px; font-weight: 700; }
QPushButton#nav { background: transparent; color: #c7d2ea; border: none; border-left: 4px solid transparent;
                  border-radius: 10px; text-align: left; padding: 12px 14px; font-size: 14px; font-weight: 600; }
QPushButton#nav:hover { background: rgba(255,255,255,0.08); color: white; }
QPushButton#nav:checked { background: #23417f; color: white; border-left: 4px solid white; }
QLabel#titoloPagina { font-size: 28px; font-weight: 800; color: #0f172a; }
QLabel#sottotitolo { color: #475569; font-size: 14px; padding-bottom: 6px; }
QToolTip { background: #0f172a; color: white; border: none; padding: 4px 8px; }
"""


def applica_stile(app: QApplication):
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(STILE)


def stile_chip(testo):
    """Stile inline di un'etichetta 'a pillola' colorata in base allo stato/ruolo."""
    sfondo, colore = STATI.get(testo, ("#e2e8f0", "#334155"))
    return (f"background: {sfondo}; color: {colore}; border-radius: 10px; "
            f"padding: 3px 12px; font-weight: 600;")
