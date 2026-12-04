from datetime import date, datetime, time
from enum import Enum

from store import Repository


class StatoOrdine(str, Enum):
    DA_INIZIARE = "Da Iniziare"
    IN_LAVORAZIONE = "In Lavorazione"
    COMPLETATO = "Completato"


# Ciclo di vita dell'ordine (Fig. 23): le transizioni non elencate sono vietate.
TRANSIZIONI = {
    StatoOrdine.DA_INIZIARE: [StatoOrdine.IN_LAVORAZIONE],
    StatoOrdine.IN_LAVORAZIONE: [StatoOrdine.COMPLETATO],
    StatoOrdine.COMPLETATO: [],
}


def _a_datetime(valore):
    """Accetta date, datetime o stringa ISO e restituisce un datetime."""
    if isinstance(valore, str):
        return datetime.fromisoformat(valore)
    if isinstance(valore, datetime):
        return valore
    return datetime.combine(valore, time.min)


class OrdineProduzione:
    _repo = Repository("ordini", lambda d: OrdineProduzione(**d))

    def __init__(self, id, prodotto_id, quantita, data_consegna, stato=StatoOrdine.DA_INIZIARE,
                 operatore_id=None, macchinario_id=None, creato_il="", completato_il=None):
        self.id, self.prodotto_id, self.quantita = id, prodotto_id, quantita
        self.data_consegna = _a_datetime(data_consegna)
        self.stato = StatoOrdine(stato)
        self.operatore_id, self.macchinario_id = operatore_id, macchinario_id
        self.creato_il, self.completato_il = creato_il, completato_il

    # ---------- riferimenti agli altri oggetti (salvati come id) ----------
    @property
    def prodotto(self):
        from sistema_produzione.distinta_base import ProdottoFinito
        return ProdottoFinito.ricerca_prodotto_finito(self.prodotto_id)

    @property
    def operatore(self):
        from sistema_produzione.utente import Utente
        return None if self.operatore_id is None else Utente.ricerca_utente_per_id(self.operatore_id)

    @property
    def macchinario(self):
        from sistema_produzione.macchinario import Macchinario
        return None if self.macchinario_id is None else Macchinario.ricerca_macchinario(self.macchinario_id)

    def to_dict(self):
        return {"id": self.id, "prodotto_id": self.prodotto_id, "quantita": self.quantita,
                "data_consegna": self.data_consegna.isoformat(), "stato": self.stato.value,
                "operatore_id": self.operatore_id, "macchinario_id": self.macchinario_id,
                "creato_il": self.creato_il, "completato_il": self.completato_il}

    # ---------- metodi del diagramma ----------
    @staticmethod
    def aggiungi_ordine(prodotto, quantita, data_consegna, oggi=None):
        if prodotto is None or prodotto.ricerca_prodotto_finito(prodotto.id) is None:
            raise ValueError("Prodotto finito inesistente")
        if not prodotto.ha_distinta_base():
            raise ValueError("Il prodotto non possiede una Distinta Base")
        if quantita <= 0:
            raise ValueError("La quantità deve essere maggiore di zero")
        consegna = _a_datetime(data_consegna)
        if consegna.date() < (oggi or date.today()):
            raise ValueError("La data di consegna non può essere nel passato")
        o = OrdineProduzione(OrdineProduzione._repo.nuovo_id(), prodotto.id, quantita, consegna,
                             creato_il=datetime.now().isoformat(timespec="seconds"))
        OrdineProduzione._repo.inserisci(o)
        return o

    def stati_ammissibili(self):
        return list(TRANSIZIONI[self.stato])

    def avanza_stato(self, nuovo_stato):
        """Applica una transizione del ciclo di vita. Con Completato libera anche il macchinario."""
        nuovo_stato = StatoOrdine(nuovo_stato)
        if nuovo_stato not in self.stati_ammissibili():
            raise ValueError(f"Transizione non ammessa: {self.stato.value} -> {nuovo_stato.value}")
        if nuovo_stato == StatoOrdine.COMPLETATO:
            self.completato_il = datetime.now().isoformat(timespec="seconds")
            if self.macchinario is not None:
                self.macchinario.libera()
        self.stato = nuovo_stato
        self._repo.salva()
        return True

    def get_info_ordine(self):
        return {**self.to_dict(), "prodotto": self.prodotto.nome if self.prodotto else None}

    def get_stato(self):
        return self.stato

    @staticmethod
    def ordini_in_coda():
        """Ordini Da Iniziare ordinati per data di consegna."""
        return sorted((o for o in OrdineProduzione._repo.tutti() if o.stato == StatoOrdine.DA_INIZIARE),
                      key=lambda o: o.data_consegna)

    def prendi_in_carico(self, operatore, macchinario):
        if self.stato != StatoOrdine.DA_INIZIARE:
            raise ValueError("L'ordine è già stato preso in carico")
        if macchinario is None:
            raise ValueError("Macchinario inesistente")
        macchinario.occupa()  # solleva ValueError se non disponibile
        self.operatore_id, self.macchinario_id = operatore.id, macchinario.id
        self.stato = StatoOrdine.IN_LAVORAZIONE
        self._repo.salva()
        return True

    @staticmethod
    def ricerca_ordine(ordine_id):
        return OrdineProduzione._repo.get(ordine_id)

    def rimuovi_ordine(self):
        if self.stato != StatoOrdine.DA_INIZIARE:
            raise ValueError("Si possono eliminare solo ordini Da Iniziare")
        self._repo.rimuovi(self)
        return True

    @staticmethod
    def elenco():
        return OrdineProduzione._repo.tutti()
