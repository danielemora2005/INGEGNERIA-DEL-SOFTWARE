"""Dashboard della Segretaria. Pagine (voci della sidebar): dashboard, magazzino, prodotti e distinte, ordini, macchinari, avvisi."""
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QLabel

from gestione import GestoreAvvisi, GestoreMagazzino, GestoreOrdini, GestoreUtenti
from sistema_produzione.avviso_sottoscorta import AvvisoSottoscorta
from sistema_produzione.distinta_base import ProdottoFinito
from sistema_produzione.materia_prima import MateriaPrima
from sistema_produzione.ordine_produzione import OrdineProduzione, StatoOrdine
from view.componenti import (Card, MacchinariWidget, VistaPagine, bottoni, chiedi, combo, conferma, crea_pagina,
                             crea_tabella, data, decimale, esegui, intero, riempi, riga_cards, sezione,
                             serve_selezione, testo)

IDX_AVVISI = 5


def _vuoto(messaggio):
    raise ValueError(messaggio)


class SegretariaView(VistaPagine):
    VOCI = [("Dashboard", "home"), ("Magazzino", "box"), ("Distinte base", "list"),
            ("Ordini di produzione", "orders"), ("Macchinari", "gear"), ("Avvisi", "bell")]

    def __init__(self):
        super().__init__()
        self.aggiungi(self._pagina_dashboard())
        self.aggiungi(self._pagina_magazzino())
        self.aggiungi(self._pagina_distinte())
        self.aggiungi(self._pagina_ordini())
        self.aggiungi(self._pagina_macchinari())
        self.aggiungi(self._pagina_avvisi())
        self.timer = QTimer(self)  # RNF5: avviso visibile entro 2 s (polling a 1 s)
        self.timer.timeout.connect(self.aggiorna_avvisi)
        self.timer.start(1000)
        self.refresh()

    def badge(self):
        return {IDX_AVVISI: len(GestoreAvvisi.avvisi_non_letti())}

    # ---------- dashboard ----------
    def _pagina_dashboard(self):
        nome = GestoreUtenti.user_session.nome if GestoreUtenti.user_session else ""
        w, lay = crea_pagina(f"Ciao, {nome}!", "Ecco una panoramica delle attività di oggi.")
        self.card_materie = Card("Materie prime", "0", "#2563eb")
        self.card_sotto = Card("In sottoscorta", "0", "#dc2626")
        self.card_coda = Card("Ordini in coda", "0", "#7c3aed")
        self.card_lav = Card("In lavorazione", "0", "#d97706")
        self.banner = QLabel()
        self.t_rec = crea_tabella(["ID", "Prodotto", "Qtà", "Consegna", "Stato"])
        lay.addLayout(riga_cards(self.card_materie, self.card_sotto, self.card_coda, self.card_lav))
        lay.addWidget(self.banner)
        lay.addWidget(sezione("Ordini di produzione recenti"))
        lay.addWidget(self.t_rec)
        return w

    # ---------- magazzino (RF3, RF4, RF5) ----------
    def _pagina_magazzino(self):
        w, lay = crea_pagina("Magazzino", "Materie prime, giacenze e soglie di sottoscorta.")
        self.t_mat = crea_tabella(["ID", "Materia prima", "UM", "Giacenza", "Soglia minima", "Stato"])
        lay.addWidget(self.t_mat)
        lay.addLayout(bottoni(("Nuova", self.nuova_materia), ("Modifica", self.modifica_materia),
                              ("Elimina", self.elimina_materia), ("Carico", self.carico),
                              ("Imposta sottoscorta", self.soglia)))
        return w

    def _materia(self):
        i = serve_selezione(self, self.t_mat, "una materia prima")
        return None if i is None else MateriaPrima.ricerca_materia_prima(i)

    def nuova_materia(self):
        v = chiedi(self, "Nuova materia prima", [("n", "Nome", testo()), ("u", "Unità di misura", testo("kg")),
                                                 ("g", "Giacenza iniziale", decimale())])
        if v and esegui(self, lambda: GestoreMagazzino.aggiungi_materia_prima(v["n"], v["u"], v["g"])):
            self.refresh()

    def modifica_materia(self):
        m = self._materia()
        if m is None:
            return
        v = chiedi(self, "Modifica materia prima", [("n", "Nome", testo(m.nome)), ("u", "Unità di misura", testo(m.unita_misura))])
        if v and esegui(self, lambda: GestoreMagazzino.modifica_materia_prima(m, v["n"], v["u"])):
            self.refresh()

    def elimina_materia(self):
        m = self._materia()
        if m is not None and conferma(self, "Eliminare la materia prima selezionata?"):
            if esegui(self, lambda: GestoreMagazzino.elimina_materia_prima(m)):
                self.refresh()

    def carico(self):
        m = self._materia()
        if m is None:
            return
        v = chiedi(self, "Carico da fornitore", [("q", "Quantità ricevuta", decimale(0, 1e9, 1))])
        if v and esegui(self, lambda: GestoreMagazzino.carico_materia_prima(m, v["q"]), "Giacenza aggiornata."):
            self.refresh()

    def soglia(self):
        m = self._materia()
        if m is None:
            return
        v = chiedi(self, "Soglia di sottoscorta", [("s", "Soglia minima", decimale(0, 1e9, m.soglia_sottoscorta or 0))])
        if v and esegui(self, lambda: GestoreMagazzino.imposta_sottoscorta(m, v["s"]), "Soglia salvata."):
            self.refresh()

    # ---------- prodotti e distinte (RF6) ----------
    def _pagina_distinte(self):
        w, lay = crea_pagina("Distinte base", "Prodotti finiti e materie prime necessarie per produrne una unità.")
        self.t_prod = crea_tabella(["ID", "Prodotto finito", "Descrizione", "Distinta Base (per 1 unità)"])
        lay.addWidget(self.t_prod)
        lay.addLayout(bottoni(("Nuovo prodotto", self.nuovo_prodotto), ("Modifica prodotto", self.modifica_prodotto),
                              ("Elimina prodotto", self.elimina_prodotto),
                              ("Crea / modifica Distinta Base", self.distinta)))
        return w

    def _prodotto(self):
        i = serve_selezione(self, self.t_prod, "un prodotto finito")
        return None if i is None else ProdottoFinito.ricerca_prodotto_finito(i)

    def nuovo_prodotto(self):
        v = chiedi(self, "Nuovo prodotto finito", [("n", "Nome", testo()), ("d", "Descrizione", testo())])
        if v and esegui(self, lambda: GestoreMagazzino.aggiungi_prodotto_finito(v["n"], v["d"])):
            self.refresh()

    def modifica_prodotto(self):
        p = self._prodotto()
        if p is None:
            return
        v = chiedi(self, "Modifica prodotto finito", [("n", "Nome", testo(p.nome)), ("d", "Descrizione", testo(p.descrizione))])
        if v and esegui(self, lambda: GestoreMagazzino.modifica_prodotto_finito(p, v["n"], v["d"])):
            self.refresh()

    def elimina_prodotto(self):
        p = self._prodotto()
        if p is not None and conferma(self, "Eliminare il prodotto selezionato? Verrà eliminata anche la sua Distinta Base."):
            if esegui(self, lambda: GestoreMagazzino.elimina_prodotto_finito(p)):
                self.refresh()

    def distinta(self):
        i = serve_selezione(self, self.t_prod, "un prodotto finito")
        if i is None:
            return
        prodotto = ProdottoFinito.ricerca_prodotto_finito(i)
        materie = GestoreMagazzino.materie_prime()
        if not materie:
            esegui(self, lambda: _vuoto("Inserisci prima delle materie prime"))
            return
        d = prodotto.distinta_base
        esistenti = {r.materia_prima_id: r.quantita for r in d.righe} if d else {}
        campi = [(m.id, f"{m.nome} ({m.unita_misura})", decimale(0, 1e6, esistenti.get(m.id, 0))) for m in materie]
        v = chiedi(self, "Distinta Base: quantità per 1 unità (0 = materia non usata)", campi)
        if v is None:
            return
        righe = [(MateriaPrima.ricerca_materia_prima(mid), q) for mid, q in v.items() if q > 0]
        if esegui(self, lambda: GestoreMagazzino.crea_distinta_base(prodotto, righe), "Distinta Base salvata."):
            self.refresh()

    # ---------- ordini (RF9) ----------
    def _pagina_ordini(self):
        w, lay = crea_pagina("Ordini di produzione", "Inserisci i nuovi ordini e controlla il loro avanzamento.")
        self.t_ord = crea_tabella(["ID", "Prodotto", "Qtà", "Consegna", "Stato", "Operatore", "Macchinario"])
        lay.addWidget(self.t_ord)
        lay.addLayout(bottoni(("Nuovo ordine", self.nuovo_ordine), ("Elimina (solo Da Iniziare)", self.elimina_ordine)))
        return w

    def nuovo_ordine(self):
        prodotti = [(p.nome, p.id) for p in GestoreMagazzino.prodotti_finiti()]
        if not prodotti:
            esegui(self, lambda: _vuoto("Nessun prodotto finito in anagrafica"))
            return
        v = chiedi(self, "Nuovo ordine di produzione", [("p", "Prodotto", combo(prodotti)),
                                                        ("q", "Quantità", intero()), ("d", "Data consegna", data())])
        if v and esegui(self, lambda: GestoreOrdini.crea_ordine(ProdottoFinito.ricerca_prodotto_finito(v["p"]),
                                                                v["q"], v["d"]), "Ordine inserito in coda."):
            self.refresh()

    def elimina_ordine(self):
        i = serve_selezione(self, self.t_ord, "un ordine")
        if i is not None and conferma(self, "Eliminare l'ordine selezionato?"):
            if esegui(self, lambda: GestoreOrdini.elimina_ordine(OrdineProduzione.ricerca_ordine(i))):
                self.refresh()

    # ---------- macchinari (RF8) ----------
    def _pagina_macchinari(self):
        w, lay = crea_pagina("Macchinari", "Anagrafica dei macchinari dell'officina e loro stato.")
        self.macchinari = MacchinariWidget()
        lay.addWidget(self.macchinari)
        return w

    # ---------- avvisi (RF7) ----------
    def _pagina_avvisi(self):
        w, lay = crea_pagina("Avvisi di sottoscorta", "Materie prime scese sotto la soglia minima.")
        self.t_avv = crea_tabella(["ID", "Materia prima", "Giacenza", "Soglia", "Data", "Letto"])
        lay.addWidget(self.t_avv)
        lay.addLayout(bottoni(("Segna come letto", self.letto)))
        return w

    def letto(self):
        i = serve_selezione(self, self.t_avv, "un avviso")
        if i is not None:
            GestoreAvvisi.segna_come_letto(AvvisoSottoscorta.ricerca_avviso(i))
            self.aggiorna_avvisi()

    def aggiorna_avvisi(self):
        n = len(GestoreAvvisi.avvisi_non_letti())
        if n:
            self.banner.setText(f"⚠  {n} avviso/i di sottoscorta da gestire: apri la voce «Avvisi» del menu")
            self.banner.setStyleSheet("background: #fee2e2; color: #991b1b; border: 1px solid #fecaca; "
                                      "border-radius: 8px; padding: 9px 14px; font-weight: 600;")
            self.banner.show()
        else:
            self.banner.hide()
        self.aggiorna_kpi()
        righe = []
        for a in reversed(GestoreAvvisi.avvisi()):
            m = a.materia_prima
            righe.append((a.id, m.nome if m else "-", f"{m.giacenza:g}" if m else "-",
                          f"{m.soglia_sottoscorta:g}" if m and m.soglia_sottoscorta is not None else "-",
                          a.data.strftime("%d/%m/%Y %H:%M"), "sì" if a.letto else "no"))
        riempi(self.t_avv, righe)

    def aggiorna_kpi(self):
        materie = GestoreMagazzino.materie_prime()
        self.card_materie.imposta(len(materie))
        self.card_sotto.imposta(sum(1 for m in materie if m.is_sottoscorta()))
        self.card_coda.imposta(len(GestoreOrdini.ordini_in_coda()))
        self.card_lav.imposta(len(GestoreOrdini.ordini(StatoOrdine.IN_LAVORAZIONE)))

    def refresh(self):
        riempi(self.t_mat, [(m.id, m.nome, m.unita_misura, f"{m.giacenza:g}",
                             "-" if m.soglia_sottoscorta is None else f"{m.soglia_sottoscorta:g}", m.stato.value)
                            for m in GestoreMagazzino.materie_prime()])

        def riga_distinta(p):
            d = p.distinta_base
            return "(nessuna)" if not d else ", ".join(f"{r.materia_prima.nome}: {r.quantita:g}" for r in d.righe)
        riempi(self.t_prod, [(p.id, p.nome, p.descrizione, riga_distinta(p)) for p in GestoreMagazzino.prodotti_finiti()])
        ordini = GestoreOrdini.ordini()
        riempi(self.t_ord, [(o.id, o.prodotto.nome, o.quantita, o.data_consegna.strftime("%d/%m/%Y"), o.stato.value,
                             GestoreUtenti.nome_di(o.operatore), o.macchinario.nome if o.macchinario else "-")
                            for o in ordini])
        riempi(self.t_rec, [(o.id, o.prodotto.nome, o.quantita, o.data_consegna.strftime("%d/%m/%Y"), o.stato.value)
                            for o in reversed(ordini[-5:])])
        self.macchinari.refresh()
        self.aggiorna_avvisi()
