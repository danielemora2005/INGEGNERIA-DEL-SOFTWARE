"""Unit test del sistema MES/ERP.

Si testano i Controller (package Gestione) e le regole di dominio, senza interfaccia grafica.
I test sono raggruppati per funzione principale, come nella sezione 9.3 della tesina:

  1. gestione utenti        -> login, password, e-mail, CRUD account            (RF1, RF2, RNF3, RNF4)
  2. gestione magazzino     -> carico, soglia, prodotti finiti, distinta, alert  (RF3-RF7, RF16)
  3. gestione ordini        -> creazione, presa in carico, stati, scarico        (RF9-RF13, RNF5)
  4. statistiche e backup   -> consumi, ordini completati, backup alle 23:00     (RF14, RF15, RNF6)

Esecuzione:  python -m unittest tests.test_mes -v
Ogni test usa una cartella dati temporanea, quindi i dati reali non vengono toccati.
"""
import os
import sys
import tempfile
import time
import unittest
from datetime import date, datetime, timedelta
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gestione import (avvia, GestoreUtenti, GestoreMagazzino, GestoreMacchinari, GestoreOrdini,
                      GestoreAvvisi, GestoreStatistiche, GestoreBackup)
from sistema_produzione.utente import Utente, Operatore
from sistema_produzione.distinta_base import DistintaBase
from sistema_produzione.materia_prima import MateriaPrima
from sistema_produzione.ordine_produzione import OrdineProduzione, StatoOrdine
from sistema_produzione.macchinario import StatoMacchinario


class BaseTest(unittest.TestCase):
    """Dati di partenza: acciaio (100 kg, soglia 20), viti (500 pz, soglia 50),
    un prodotto 'Tavolo' che usa 10 kg di acciaio e 8 viti, un tornio e un operatore."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        avvia(self.tmp.name)
        self.acciaio = GestoreMagazzino.aggiungi_materia_prima("Acciaio", "kg", 100)
        self.viti = GestoreMagazzino.aggiungi_materia_prima("Viti", "pz", 500)
        GestoreMagazzino.imposta_sottoscorta(self.acciaio, 20)
        GestoreMagazzino.imposta_sottoscorta(self.viti, 50)
        self.tavolo = GestoreMagazzino.aggiungi_prodotto_finito("Tavolo")
        GestoreMagazzino.crea_distinta_base(self.tavolo, [(self.acciaio, 10), (self.viti, 8)])
        self.tornio = GestoreMacchinari.aggiungi_macchinario("Tornio 1", "Tornio")
        self.operatore = GestoreUtenti.crea_account("Mario", "Verdi", "mario@mes.it", "Operatore1", "operatore")
        self.domani = date.today() + timedelta(days=1)

    def tearDown(self):
        GestoreUtenti.reset_sessione()
        self.tmp.cleanup()

    def ordine_in_lavorazione(self, quantita=1):
        ordine = GestoreOrdini.crea_ordine(self.tavolo, quantita, self.domani)
        GestoreOrdini.prendi_in_carico(ordine, self.operatore, self.tornio)
        return ordine


# =============== 1. gestione utenti ===============
class TestUtenti(BaseTest):
    def test_login_valido(self):
        self.assertTrue(GestoreUtenti.login("admin@mes.it", "Admin1234"))
        self.assertTrue(GestoreUtenti.is_logged)
        self.assertEqual(GestoreUtenti.user_session.ruolo, "amministratore")

    def test_login_email_errata(self):
        self.assertFalse(GestoreUtenti.login("sbagliata@mes.it", "Admin1234"))
        self.assertFalse(GestoreUtenti.is_logged)

    def test_login_password_errata(self):
        self.assertFalse(GestoreUtenti.login("admin@mes.it", "sbagliata1"))
        self.assertIsNone(GestoreUtenti.user_session)

    def test_logout(self):
        GestoreUtenti.login("mario@mes.it", "Operatore1")
        self.assertTrue(GestoreUtenti.logout())
        self.assertFalse(GestoreUtenti.is_logged)

    def test_password_debole(self):
        for password in ("corta1", "con spazio 1", "simboli!!123"):
            self.assertFalse(GestoreUtenti.valida_password(password))
            with self.assertRaises(ValueError):
                GestoreUtenti.crea_account("Anna", "Neri", "anna@mes.it", password, "segretaria")
        self.assertTrue(GestoreUtenti.valida_password("Password12"))

    def test_email_duplicata(self):
        self.assertFalse(GestoreUtenti.email_disponibile("MARIO@mes.it"))  # case-insensitive
        with self.assertRaises(ValueError):
            GestoreUtenti.crea_account("Luca", "Gialli", "mario@mes.it", "Password12", "operatore")

    def test_crea_account(self):
        utente = GestoreUtenti.crea_account("Anna", "Neri", "anna@mes.it", "Segretaria1", "segretaria")
        self.assertEqual(Utente.ricerca_utente("anna@mes.it"), utente)
        self.assertEqual(utente.ruolo, "segretaria")
        self.assertNotIn("Segretaria1", utente.password)  # salvata come hash

    def test_modifica_account(self):
        GestoreUtenti.modifica_account(self.operatore, "Marco", "Verdi", "marco@mes.it", "NuovaPass1")
        self.assertFalse(GestoreUtenti.login("mario@mes.it", "Operatore1"))
        self.assertTrue(GestoreUtenti.login("marco@mes.it", "NuovaPass1"))

    def test_elimina_account(self):
        GestoreUtenti.elimina_account(self.operatore)
        self.assertIsNone(Utente.ricerca_utente("mario@mes.it"))
        with self.assertRaises(ValueError):  # l'amministratore non si elimina
            GestoreUtenti.elimina_account(Utente.ricerca_utente("admin@mes.it"))

    def test_operatore_con_ordini_attivi_non_eliminabile(self):
        self.ordine_in_lavorazione()
        with self.assertRaises(ValueError):
            GestoreUtenti.elimina_account(self.operatore)
        self.assertIsNotNone(Utente.ricerca_utente("mario@mes.it"))
        self.assertEqual(self.tornio.stato, StatoMacchinario.OCCUPATO)


# =============== 2. gestione magazzino e avvisi ===============
class TestMagazzino(BaseTest):
    def test_carico_materia_prima(self):
        GestoreMagazzino.carico_materia_prima(self.acciaio, 50)
        self.assertEqual(self.acciaio.giacenza, 150)

    def test_carico_quantita_non_valida(self):
        with self.assertRaises(ValueError):
            GestoreMagazzino.carico_materia_prima(self.acciaio, 0)
        with self.assertRaises(ValueError):
            GestoreMagazzino.carico_materia_prima(self.acciaio, -5)

    def test_scarica_giacenza(self):
        self.assertTrue(self.acciaio.scarica_giacenza(30))
        self.assertEqual(self.acciaio.giacenza, 70)
        self.assertFalse(self.acciaio.scarica_giacenza(500))  # insufficiente: non cambia nulla
        self.assertEqual(self.acciaio.giacenza, 70)

    def test_soglia_negativa_rifiutata(self):
        with self.assertRaises(ValueError):
            GestoreMagazzino.imposta_sottoscorta(self.acciaio, -1)

    def test_crea_distinta_base(self):
        self.assertTrue(self.tavolo.ha_distinta_base())
        righe = self.tavolo.distinta_base.preleva_righe()
        self.assertEqual([(r.materia_prima.nome, r.quantita) for r in righe], [("Acciaio", 10), ("Viti", 8)])

    def test_distinta_base_non_valida(self):
        with self.assertRaises(ValueError):  # vuota
            GestoreMagazzino.crea_distinta_base(self.tavolo, [])
        with self.assertRaises(ValueError):  # quantità nulla
            GestoreMagazzino.crea_distinta_base(self.tavolo, [(self.acciaio, 0)])

    def test_elimina_materia_usata_in_distinta(self):
        with self.assertRaises(ValueError):
            GestoreMagazzino.elimina_materia_prima(self.acciaio)

    def test_modifica_prodotto_finito(self):
        GestoreMagazzino.modifica_prodotto_finito(self.tavolo, "Tavolo da lavoro", "Piano in acciaio")
        self.assertEqual(self.tavolo.nome, "Tavolo da lavoro")
        self.assertEqual(self.tavolo.descrizione, "Piano in acciaio")
        with self.assertRaises(ValueError):  # il nome è obbligatorio
            GestoreMagazzino.modifica_prodotto_finito(self.tavolo, "  ")

    def test_elimina_prodotto_finito(self):
        distinta = self.tavolo.distinta_base
        GestoreMagazzino.elimina_prodotto_finito(self.tavolo)
        self.assertNotIn(self.tavolo, GestoreMagazzino.prodotti_finiti())
        self.assertNotIn(distinta, DistintaBase.elenco())  # la distinta viene eliminata con il prodotto

    def test_prodotto_usato_in_un_ordine_non_eliminabile(self):
        GestoreOrdini.crea_ordine(self.tavolo, 1, self.domani)
        with self.assertRaises(ValueError):
            GestoreMagazzino.elimina_prodotto_finito(self.tavolo)
        self.assertIn(self.tavolo, GestoreMagazzino.prodotti_finiti())

    def test_alert_sottoscorta(self):
        GestoreMagazzino.imposta_sottoscorta(self.acciaio, 500)  # la giacenza (100) scende sotto la soglia
        avvisi = GestoreAvvisi.avvisi_non_letti()
        self.assertEqual(len(avvisi), 1)
        self.assertEqual(avvisi[0].materia_prima, self.acciaio)

    def test_un_solo_avviso_aperto_per_materia(self):
        GestoreMagazzino.imposta_sottoscorta(self.acciaio, 500)
        GestoreMagazzino.imposta_sottoscorta(self.acciaio, 600)
        self.assertEqual(len(GestoreAvvisi.avvisi_non_letti()), 1)
        GestoreAvvisi.segna_come_letto(GestoreAvvisi.avvisi()[0])
        self.assertEqual(GestoreAvvisi.avvisi_non_letti(), [])

    def test_nessun_alert_senza_soglia(self):
        materia = GestoreMagazzino.aggiungi_materia_prima("Senza soglia", "pz", 1)
        self.assertFalse(GestoreMagazzino.verifica_sottoscorta(materia))
        self.assertEqual(GestoreAvvisi.avvisi_non_letti(), [])


# =============== 3. gestione ordini ===============
class TestOrdini(BaseTest):
    def test_ordine_senza_distinta_bloccato(self):
        senza_bom = GestoreMagazzino.aggiungi_prodotto_finito("Sedia")
        with self.assertRaises(ValueError):
            GestoreOrdini.crea_ordine(senza_bom, 1, self.domani)

    def test_ordine_quantita_o_data_non_valide(self):
        with self.assertRaises(ValueError):
            GestoreOrdini.crea_ordine(self.tavolo, 0, self.domani)
        with self.assertRaises(ValueError):
            GestoreOrdini.crea_ordine(self.tavolo, 1, date.today() - timedelta(days=1))

    def test_ordine_creato_da_iniziare(self):
        ordine = GestoreOrdini.crea_ordine(self.tavolo, 3, self.domani)
        self.assertEqual(ordine.stato, StatoOrdine.DA_INIZIARE)
        self.assertIn(ordine, GestoreOrdini.ordini_in_coda())

    def test_coda_ordinata_per_data_di_consegna(self):
        tardi = GestoreOrdini.crea_ordine(self.tavolo, 1, date.today() + timedelta(days=9))
        presto = GestoreOrdini.crea_ordine(self.tavolo, 1, date.today() + timedelta(days=2))
        self.assertEqual(GestoreOrdini.ordini_in_coda(), [presto, tardi])

    def test_presa_in_carico(self):
        ordine = self.ordine_in_lavorazione()
        self.assertEqual(ordine.stato, StatoOrdine.IN_LAVORAZIONE)
        self.assertEqual(ordine.operatore, self.operatore)
        self.assertEqual(ordine.macchinario, self.tornio)
        self.assertEqual(self.tornio.stato, StatoMacchinario.OCCUPATO)

    def test_macchinario_occupato(self):
        self.ordine_in_lavorazione()
        altro = GestoreOrdini.crea_ordine(self.tavolo, 1, self.domani)
        with self.assertRaises(ValueError):
            GestoreOrdini.prendi_in_carico(altro, self.operatore, self.tornio)
        self.assertEqual(altro.stato, StatoOrdine.DA_INIZIARE)

    def test_ciclo_di_vita_dell_ordine(self):
        ordine = self.ordine_in_lavorazione()
        self.assertEqual(GestoreOrdini.stati_ammissibili(ordine), [StatoOrdine.COMPLETATO])
        GestoreOrdini.avanza_stato(ordine, StatoOrdine.COMPLETATO)
        self.assertEqual(ordine.stato, StatoOrdine.COMPLETATO)
        self.assertEqual(self.tornio.stato, StatoMacchinario.DISPONIBILE)  # macchinario liberato

    def test_transizione_non_ammessa(self):
        ordine = GestoreOrdini.crea_ordine(self.tavolo, 1, self.domani)  # Da Iniziare -> Completato è vietato
        with self.assertRaises(ValueError):
            GestoreOrdini.avanza_stato(ordine, StatoOrdine.COMPLETATO)
        self.assertEqual(self.acciaio.giacenza, 100)  # e nulla viene scaricato

    def test_solo_l_operatore_assegnato_puo_avanzare(self):
        ordine = self.ordine_in_lavorazione()
        GestoreUtenti.crea_account("Luca", "Gialli", "luca@mes.it", "Operatore2", "operatore")
        GestoreUtenti.login("luca@mes.it", "Operatore2")
        with self.assertRaises(ValueError):
            GestoreOrdini.avanza_stato(ordine, StatoOrdine.COMPLETATO)

    def test_scarico_automatico(self):
        ordine = self.ordine_in_lavorazione(quantita=3)
        GestoreOrdini.avanza_stato(ordine, StatoOrdine.COMPLETATO)
        self.assertEqual(self.acciaio.giacenza, 100 - 3 * 10)
        self.assertEqual(self.viti.giacenza, 500 - 3 * 8)

    def test_giacenza_insufficiente_blocca_il_completamento(self):
        ordine = self.ordine_in_lavorazione(quantita=11)  # servono 110 kg, ce ne sono 100
        with self.assertRaises(ValueError):
            GestoreOrdini.avanza_stato(ordine, StatoOrdine.COMPLETATO)
        self.assertEqual(ordine.stato, StatoOrdine.IN_LAVORAZIONE)  # stato invariato
        self.assertEqual(self.acciaio.giacenza, 100)
        self.assertEqual(self.viti.giacenza, 500)                   # tutto o niente

    def test_alert_dopo_lo_scarico_entro_2_secondi(self):
        ordine = self.ordine_in_lavorazione(quantita=9)  # restano 10 kg di acciaio, sotto la soglia di 20
        inizio = time.perf_counter()
        GestoreOrdini.avanza_stato(ordine, StatoOrdine.COMPLETATO)
        self.assertLess(time.perf_counter() - inizio, 2.0)  # RNF5
        self.assertEqual(len(GestoreAvvisi.avvisi_non_letti()), 1)

    def test_macchinario_occupa_e_libera(self):
        self.tornio.occupa()
        self.assertTrue(self.tornio.is_occupato)
        with self.assertRaises(ValueError):
            self.tornio.occupa()
        self.tornio.libera()
        self.assertFalse(self.tornio.is_occupato)


# =============== 4. statistiche, backup, persistenza ===============
class TestStatisticheBackup(BaseTest):
    def test_statistiche_consumi_e_ordini_completati(self):
        for quantita in (2, 3):
            GestoreOrdini.avanza_stato(self.ordine_in_lavorazione(quantita), StatoOrdine.COMPLETATO)
        self.assertEqual(GestoreStatistiche.ordini_completati(), 2)
        self.assertEqual(GestoreStatistiche.consumo_materie_prime(), {"Acciaio": 50.0, "Viti": 40.0})
        self.assertEqual(GestoreStatistiche.ordini_completati(al=date.today() - timedelta(days=1)), 0)

    def test_backup_registra_data_e_ora(self):
        cartella = GestoreBackup.effettua_backup(datetime(2026, 3, 10, 23, 0))
        self.assertIn("materie_prime.json", os.listdir(cartella))
        self.assertEqual(GestoreBackup.registro()[-1]["esito"], "ok")

    def test_backup_automatico_alle_23(self):
        self.assertIsNotNone(GestoreBackup.controlla_e_esegui(datetime(2026, 3, 10, 23, 0, 5)))
        self.assertIsNone(GestoreBackup.controlla_e_esegui(datetime(2026, 3, 10, 23, 30)))  # già fatto oggi
        self.assertIsNotNone(GestoreBackup.controlla_e_esegui(datetime(2026, 3, 11, 23, 1)))  # il giorno dopo

    def test_backup_fallito_viene_registrato(self):
        with mock.patch("gestione.gestore_backup.shutil.copy2", side_effect=OSError("disco pieno")):
            self.assertIsNone(GestoreBackup.effettua_backup())
        self.assertEqual(GestoreBackup.registro()[-1]["esito"], "errore")

    def test_i_dati_sopravvivono_al_riavvio(self):
        ordine = self.ordine_in_lavorazione(quantita=2)
        avvia(self.tmp.name)  # nuova esecuzione sugli stessi file
        salvato = OrdineProduzione.ricerca_ordine(ordine.id)
        self.assertEqual(salvato.stato, StatoOrdine.IN_LAVORAZIONE)
        self.assertEqual(salvato.operatore.email, "mario@mes.it")
        self.assertEqual(MateriaPrima.ricerca_materia_prima(self.acciaio.id).giacenza, 100)


if __name__ == "__main__":
    unittest.main()
