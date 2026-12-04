from enum import Enum

from store import Repository


class StatoMacchinario(str, Enum):
    """Fig. 21 della tesina: Disponibile <-> Occupato / In Manutenzione."""
    DISPONIBILE = "Disponibile"
    OCCUPATO = "Occupato"
    IN_MANUTENZIONE = "In Manutenzione"


class Macchinario:
    _repo = Repository("macchinari", lambda d: Macchinario(**d))

    def __init__(self, id, nome, tipologia, stato=StatoMacchinario.DISPONIBILE):
        self.id, self.nome, self.tipologia = id, nome, tipologia
        self.stato = StatoMacchinario(stato)

    @property
    def is_occupato(self):
        return self.stato == StatoMacchinario.OCCUPATO

    def to_dict(self):
        return {"id": self.id, "nome": self.nome, "tipologia": self.tipologia, "stato": self.stato.value}

    # ---------- metodi del diagramma ----------
    @staticmethod
    def aggiungi_macchinario(nome, tipologia):
        if not nome.strip() or not tipologia.strip():
            raise ValueError("Nome e tipologia sono obbligatori")
        m = Macchinario(Macchinario._repo.nuovo_id(), nome.strip(), tipologia.strip())
        Macchinario._repo.inserisci(m)
        return m

    def get_info_macchinario(self):
        return {**self.to_dict(), "is_occupato": self.is_occupato}

    def occupa(self):
        if self.stato != StatoMacchinario.DISPONIBILE:
            raise ValueError(f"Il macchinario '{self.nome}' non è disponibile ({self.stato.value})")
        self.stato = StatoMacchinario.OCCUPATO
        self._repo.salva()

    def libera(self):
        if self.stato == StatoMacchinario.OCCUPATO:
            self.stato = StatoMacchinario.DISPONIBILE
            self._repo.salva()

    def modifica_macchinario(self, nome, tipologia):
        if not nome.strip() or not tipologia.strip():
            raise ValueError("Nome e tipologia sono obbligatori")
        self.nome, self.tipologia = nome.strip(), tipologia.strip()
        self._repo.salva()

    @staticmethod
    def ricerca_macchinario(macchinario_id):
        return Macchinario._repo.get(macchinario_id)

    def rimuovi_macchinario(self):
        if self.is_occupato:
            raise ValueError("Il macchinario è usato da un ordine In Lavorazione: impossibile eliminarlo")
        self._repo.rimuovi(self)
        return True

    # ---------- manutenzione (macchina a stati, Fig. 21) ----------
    def avvia_manutenzione(self):
        if self.stato != StatoMacchinario.DISPONIBILE:
            raise ValueError("Solo un macchinario disponibile può andare in manutenzione")
        self.stato = StatoMacchinario.IN_MANUTENZIONE
        self._repo.salva()

    def termina_manutenzione(self):
        if self.stato != StatoMacchinario.IN_MANUTENZIONE:
            raise ValueError("Il macchinario non è in manutenzione")
        self.stato = StatoMacchinario.DISPONIBILE
        self._repo.salva()

    @staticmethod
    def elenco():
        return Macchinario._repo.tutti()
