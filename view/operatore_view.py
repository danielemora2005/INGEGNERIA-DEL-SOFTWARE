"""Dashboard dell'Operatore. Pagine (voci della sidebar): dashboard, ordini in coda, i miei ordini."""
from PyQt6.QtCore import QTimer

from gestione import GestoreMacchinari, GestoreOrdini, GestoreUtenti
from sistema_produzione.macchinario import Macchinario
from sistema_produzione.ordine_produzione import OrdineProduzione, StatoOrdine
from view.componenti import (Card, VistaPagine, bottoni, chiedi, combo, crea_pagina, crea_tabella, esegui, nota,
                             riempi, riga_cards, sezione, serve_selezione)


class OperatoreView(VistaPagine):
    VOCI = [("Dashboard", "home"), ("Ordini in coda", "orders"), ("I miei ordini", "list")]

    def __init__(self):
        super().__init__()
        self.aggiungi(self._pagina_dashboard())
        self.aggiungi(self._pagina_coda())
        self.aggiungi(self._pagina_miei())
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(3000)
        self.refresh()

    @property
    def utente(self):
        return GestoreUtenti.user_session

    # ---------- dashboard ----------
    def _pagina_dashboard(self):
        nome = self.utente.nome if self.utente else ""
        w, lay = crea_pagina(f"Ciao, {nome}!", "Ecco una panoramica delle lavorazioni di oggi.")
        self.card_coda = Card("Ordini in coda", "0", "#7c3aed")
        self.card_miei = Card("I miei ordini attivi", "0", "#d97706")
        self.t_prossimi = crea_tabella(["ID", "Prodotto", "Qtà", "Consegna"])
        lay.addLayout(riga_cards(self.card_coda, self.card_miei))
        lay.addWidget(sezione("Prossimi ordini da lavorare"))
        lay.addWidget(self.t_prossimi)
        return w

    # ---------- coda (RF10, RF11) ----------
    def _pagina_coda(self):
        w, lay = crea_pagina("Ordini in coda", "Ordinati per data di consegna: gli ordini più urgenti sono in alto.")
        self.t_coda = crea_tabella(["ID", "Prodotto", "Qtà", "Consegna"])
        lay.addWidget(self.t_coda)
        lay.addLayout(bottoni(("Prendi in carico", self.prendi_in_carico)))
        return w

    def prendi_in_carico(self):
        i = serve_selezione(self, self.t_coda, "un ordine in coda")
        if i is None:
            return
        liberi = [(f"{m.nome} ({m.tipologia})", m.id) for m in GestoreMacchinari.macchinari_disponibili()]
        if not liberi:
            esegui(self, lambda: (_ for _ in ()).throw(ValueError("Nessun macchinario disponibile")))
            return
        v = chiedi(self, "Scegli il macchinario", [("m", "Macchinario", combo(liberi))])
        if v and esegui(self, lambda: GestoreOrdini.prendi_in_carico(
                OrdineProduzione.ricerca_ordine(i), self.utente, Macchinario.ricerca_macchinario(v["m"])),
                "Ordine preso in carico."):
            self.refresh()

    # ---------- i miei ordini (RF12) ----------
    def _pagina_miei(self):
        w, lay = crea_pagina("I miei ordini", "Gli ordini che hai preso in carico e non sono ancora completati.")
        self.t_miei = crea_tabella(["ID", "Prodotto", "Qtà", "Consegna", "Stato", "Macchinario"])
        lay.addWidget(self.t_miei)
        lay.addLayout(bottoni(("Aggiorna stato", self.avanza)))
        return w

    def avanza(self):
        i = serve_selezione(self, self.t_miei, "un tuo ordine")
        if i is None:
            return
        ordine = OrdineProduzione.ricerca_ordine(i)
        ammessi = [(st.value, st.value) for st in GestoreOrdini.stati_ammissibili(ordine)]
        if not ammessi:
            esegui(self, lambda: (_ for _ in ()).throw(ValueError("Nessuna transizione disponibile")))
            return
        v = chiedi(self, "Nuovo stato", [("s", "Stato", combo(ammessi))])
        if v and esegui(self, lambda: GestoreOrdini.avanza_stato(ordine, StatoOrdine(v["s"])), "Stato aggiornato."):
            self.refresh()

    def refresh(self):
        if self.utente is None:
            return
        coda, miei = GestoreOrdini.ordini_in_coda(), GestoreOrdini.ordini_operatore(self.utente)
        self.card_coda.imposta(len(coda))
        self.card_miei.imposta(len(miei))
        riga_coda = [(x.id, x.prodotto.nome, x.quantita, x.data_consegna.strftime("%d/%m/%Y")) for x in coda]
        riempi(self.t_coda, riga_coda)
        riempi(self.t_prossimi, riga_coda[:5])
        riempi(self.t_miei, [(x.id, x.prodotto.nome, x.quantita, x.data_consegna.strftime("%d/%m/%Y"),
                              x.stato.value, x.macchinario.nome if x.macchinario else "-") for x in miei])
