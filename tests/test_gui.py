"""Controllo di base dell'interfaccia (opzionale, non descritto nella tesina).

Verifica in modalità offscreen che login, sidebar e dashboard dei tre ruoli si costruiscano senza errori.
Viene saltato se PyQt6 non è installato.   Esecuzione:  python -m unittest tests.test_gui -v
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gestione import avvia, GestoreUtenti, GestoreMagazzino

try:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication
    from view.main_window import MainWindow
    HA_QT = True
except ImportError:
    HA_QT = False


@unittest.skipUnless(HA_QT, "PyQt6 non installato")
class TestGuiSmoke(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        avvia(self.tmp.name)
        self.app = QApplication.instance() or QApplication([])

    def tearDown(self):
        GestoreUtenti.reset_sessione()
        self.tmp.cleanup()

    def test_login_e_dashboard_per_ogni_ruolo(self):
        from demo import carica_dati_demo
        carica_dati_demo()
        w = MainWindow()
        for email, pw in (("admin@mes.it", "Admin1234"), ("segretaria@mes.it", "Segretaria1"),
                          ("operatore@mes.it", "Operatore1")):
            w.login.email.setText(email)
            w.login.password.setText(pw)
            w.login.accedi()
            self.assertIs(w.stack.currentWidget(), w.vista)
            w.logout()
            self.assertIs(w.stack.currentWidget(), w.login)

    def test_sidebar_naviga_tra_le_pagine_di_ogni_ruolo(self):
        from demo import carica_dati_demo
        carica_dati_demo()
        w = MainWindow()
        self.assertTrue(w.sidebar.isHidden())  # nascosta finché non si fa il login
        attese = {"admin@mes.it": ("Admin1234", 4), "segretaria@mes.it": ("Segretaria1", 6),
                  "operatore@mes.it": ("Operatore1", 3)}
        for email, (pw, n_voci) in attese.items():
            w.login.email.setText(email)
            w.login.password.setText(pw)
            w.login.accedi()
            self.assertFalse(w.sidebar.isHidden())
            self.assertEqual(len(w.sidebar._bottoni), n_voci)  # il menu si ricostruisce a ogni ruolo
            for i in range(n_voci):
                w.sidebar._bottoni[i].click()
                self.assertEqual(w.vista.pagine.currentIndex(), i)
                self.assertTrue(w.sidebar._bottoni[i].isChecked())
            w.logout()
            self.assertTrue(w.sidebar.isHidden())

    def test_badge_avvisi_nella_sidebar(self):
        from demo import carica_dati_demo
        carica_dati_demo()
        GestoreMagazzino.imposta_sottoscorta(GestoreMagazzino.materie_prime()[0], 10_000)  # genera un avviso
        w = MainWindow()
        w.login.email.setText("segretaria@mes.it")
        w.login.password.setText("Segretaria1")
        w.login.accedi()
        self.assertIn("1", w.sidebar._bottoni[5].text())

    def test_login_errato_mostra_messaggio(self):
        w = MainWindow()
        w.login.email.setText("admin@mes.it")
        w.login.password.setText("xxxxxxxx1")
        w.login.accedi()
        self.assertEqual(w.login.errore.text(), "Credenziali errate")


if __name__ == "__main__":
    unittest.main()
