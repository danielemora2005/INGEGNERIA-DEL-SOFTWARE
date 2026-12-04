"""Dashboard dell'Amministratore. Pagine (voci della sidebar): utenti, macchinari, statistiche, backup."""
from datetime import datetime

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from gestione import GestoreBackup, GestoreStatistiche, GestoreUtenti, ricarica
from sistema_produzione.utente import Ruolo, Utente
from view.componenti import (Card, GraficoBarre, MacchinariWidget, VistaPagine, bottoni, chiedi, combo, conferma,
                             crea_pagina, crea_tabella, data, esegui, nota, riempi, riga_cards, sezione,
                             serve_selezione, testo)


class AdminView(VistaPagine):
    VOCI = [("Utenti", "users"), ("Macchinari", "gear"), ("Statistiche", "chart"), ("Backup", "save")]

    def __init__(self):
        super().__init__()
        self.aggiungi(self._pagina_utenti())
        self.aggiungi(self._pagina_macchinari())
        self.aggiungi(self._pagina_statistiche())
        self.aggiungi(self._pagina_backup())
        self.refresh()

    # ---------- utenti (RF2) ----------
    def _pagina_utenti(self):
        w, lay = crea_pagina("Utenti", "Crea, modifica ed elimina gli account di segretarie e operatori.")
        self.t_utenti = crea_tabella(["ID", "Nome", "Cognome", "E-mail", "Ruolo"])
        lay.addWidget(self.t_utenti)
        lay.addLayout(bottoni(("Nuovo account", self.nuovo_utente), ("Modifica", self.modifica_utente),
                              ("Elimina", self.elimina_utente)))
        return w

    def nuovo_utente(self):
        v = chiedi(self, "Nuovo account", [
            ("nome", "Nome", testo()), ("cognome", "Cognome", testo()), ("email", "E-mail", testo()),
            ("pw", "Password (min. 8 alfanumerici)", testo(password=True)),
            ("ruolo", "Ruolo", combo([("Operatore", Ruolo.OPERATORE.value), ("Segretaria", Ruolo.SEGRETARIA.value)]))])
        if v and esegui(self, lambda: GestoreUtenti.crea_account(v["nome"], v["cognome"], v["email"], v["pw"], v["ruolo"]),
                        "Account creato."):
            self.refresh()

    def modifica_utente(self):
        i = serve_selezione(self, self.t_utenti, "un account")
        if i is None:
            return
        u = Utente.ricerca_utente_per_id(i)
        v = chiedi(self, "Modifica account", [
            ("nome", "Nome", testo(u.nome)), ("cognome", "Cognome", testo(u.cognome)), ("email", "E-mail", testo(u.email)),
            ("pw", "Nuova password (vuoto = invariata)", testo(password=True))])
        if v and esegui(self, lambda: GestoreUtenti.modifica_account(u, v["nome"], v["cognome"], v["email"], v["pw"] or None),
                        "Account aggiornato."):
            self.refresh()

    def elimina_utente(self):
        i = serve_selezione(self, self.t_utenti, "un account")
        if i is not None and conferma(self, "Eliminare l'account selezionato?"):
            if esegui(self, lambda: GestoreUtenti.elimina_account(Utente.ricerca_utente_per_id(i)), "Account eliminato."):
                self.refresh()

    # ---------- macchinari (RF8) ----------
    def _pagina_macchinari(self):
        w, lay = crea_pagina("Macchinari", "Anagrafica dei macchinari dell'officina e loro stato.")
        self.macchinari = MacchinariWidget()
        lay.addWidget(self.macchinari)
        return w

    # ---------- statistiche (RF14) ----------
    def _pagina_statistiche(self):
        w, lay = crea_pagina("Statistiche", "Consumi di materie prime e produzione nel periodo scelto.")
        self.dal = data(QDate.currentDate().addDays(-30))
        self.al = data()
        b = QPushButton("Aggiorna")
        b.clicked.connect(self.aggiorna_statistiche)
        esporta = QPushButton("Esporta report…")
        esporta.clicked.connect(self.esporta_report)
        filtri = QHBoxLayout()
        for x in (QLabel("Dal"), self.dal, QLabel("Al"), self.al, b, esporta):
            filtri.addWidget(x)
        filtri.addStretch()
        self.card_ordini = Card("Ordini completati", "0", "#16a34a")
        self.card_pezzi = Card("Pezzi prodotti", "0", "#2563eb")
        self.card_tipi = Card("Materie consumate", "0", "#d97706")
        self.t_consumi = crea_tabella(["Materia prima", "Consumo"])
        self.t_prodotti = crea_tabella(["Prodotto", "Pezzi completati"])
        self.grafico = GraficoBarre("Consumi materie prime")
        lay.addLayout(filtri)
        lay.addLayout(riga_cards(self.card_ordini, self.card_pezzi, self.card_tipi))
        tabelle = QHBoxLayout()
        tabelle.setSpacing(12)
        sx, dx = QVBoxLayout(), QVBoxLayout()
        sx.addWidget(sezione("Consumi per materia prima"))
        sx.addWidget(self.t_consumi)
        dx.addWidget(sezione("Produzione per prodotto"))
        dx.addWidget(self.t_prodotti)
        tabelle.addLayout(sx)
        tabelle.addLayout(dx)
        lay.addLayout(tabelle)
        lay.addWidget(self.grafico)
        return w

    def aggiorna_statistiche(self):
        dal, al = self.dal.date().toPyDate(), self.al.date().toPyDate()
        st = GestoreStatistiche
        consumi = st.consumo_materie_prime(dal, al)
        pezzi = st.pezzi_per_prodotto(dal, al)
        self.card_ordini.imposta(st.ordini_completati(dal, al))
        self.card_pezzi.imposta(sum(pezzi.values()))
        self.card_tipi.imposta(len(consumi))
        riempi(self.t_consumi, [(n, f"{q:g}") for n, q in consumi.items()])
        riempi(self.t_prodotti, [(n, q) for n, q in pezzi.items()])
        self.grafico.imposta(consumi)

    def esporta_report(self):
        dal, al = self.dal.date().toPyDate(), self.al.date().toPyDate()
        percorso, _ = QFileDialog.getSaveFileName(self, "Esporta report", "report_produzione.csv", "CSV (*.csv)")
        if percorso:
            with open(percorso, "w", encoding="utf-8") as f:
                f.write(GestoreStatistiche.assembla_dati_consumi(dal, al) + "\n\n"
                        + GestoreStatistiche.assembla_dati_ordini(dal, al) + "\n")

    # ---------- backup (RF15) ----------
    def _pagina_backup(self):
        w, lay = crea_pagina("Backup", "Copie di sicurezza dei dati.")
        self.lbl_backup = nota()
        self.t_backup = crea_tabella(["Data", "Esito", "Dettaglio"])
        lay.addWidget(self.lbl_backup)
        lay.addWidget(self.t_backup)
        lay.addLayout(bottoni(("Esegui backup ora", self.backup_ora), ("Ripristina ultimo backup", self.ripristina)))
        return w

    def backup_ora(self):
        ok = GestoreBackup.effettua_backup() is not None
        esegui(self, lambda: None if ok else (_ for _ in ()).throw(ValueError("Backup fallito, vedi registro")),
               "Backup eseguito." if ok else None)
        self.refresh()

    def ripristina(self):
        elenco = GestoreBackup.elenco()
        if not elenco:
            esegui(self, lambda: (_ for _ in ()).throw(ValueError("Nessun backup disponibile")))
            return
        if conferma(self, f"Ripristinare il backup {elenco[-1]}? I dati attuali verranno sovrascritti."):
            def azione():
                GestoreBackup.ripristina(elenco[-1])
                ricarica()
            if esegui(self, azione, "Backup ripristinato."):
                self.refresh()

    def refresh(self):
        riempi(self.t_utenti, [(u.id, u.nome, u.cognome, u.email, u.ruolo) for u in GestoreUtenti.lista()])
        self.macchinari.refresh()
        self.aggiorna_statistiche()
        prossimo = GestoreBackup.prossima_scadenza(datetime.now())
        self.lbl_backup.setText(f"Backup automatico ogni giorno alle 23:00. Prossimo: {prossimo:%d/%m/%Y %H:%M}")
        riempi(self.t_backup, [(r["data"], r["esito"], r["dettaglio"]) for r in reversed(GestoreBackup.registro())])
