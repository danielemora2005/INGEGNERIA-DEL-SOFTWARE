"""Punto di ingresso. Uso:  python main.py [--demo]"""
import sys

from PyQt6.QtWidgets import QApplication

from gestione import avvia
from view.main_window import MainWindow
from view.stile import applica_stile


def main():
    avvia("data")
    if "--demo" in sys.argv:
        from demo import carica_dati_demo
        carica_dati_demo()
    app = QApplication(sys.argv)
    applica_stile(app)
    finestra = MainWindow()
    finestra.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
