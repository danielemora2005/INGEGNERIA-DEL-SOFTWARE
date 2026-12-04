from enum import Enum

from store import Repository


class StatoMateria(str, Enum):
    """Stati della macchina a stati 'Materia Prima' (Fig. 22 della tesina)."""
    IN_STOCK = "In Stock"
    SOTTOSCORTA = "Sottoscorta"
    ESAURITO = "Esaurito"


class MateriaPrima:
    _repo = Repository("materie_prime", lambda d: MateriaPrima(**d))

    def __init__(self, id, nome, unita_misura, giacenza=0.0, soglia_sottoscorta=None):
        self.id, self.nome, self.unita_misura = id, nome, unita_misura
        self.giacenza = float(giacenza)
        self.soglia_sottoscorta = soglia_sottoscorta  # None = soglia non impostata

    def to_dict(self):
        return {"id": self.id, "nome": self.nome, "unita_misura": self.unita_misura,
                "giacenza": self.giacenza, "soglia_sottoscorta": self.soglia_sottoscorta}

    # ---------- metodi del diagramma ----------
    @staticmethod
    def aggiungi_materia_prima(nome, unita_misura, giacenza=0.0):
        if not nome.strip() or not unita_misura.strip():
            raise ValueError("Nome e unità di misura sono obbligatori")
        if giacenza < 0:
            raise ValueError("La giacenza iniziale non può essere negativa")
        m = MateriaPrima(MateriaPrima._repo.nuovo_id(), nome.strip(), unita_misura.strip(), giacenza)
        MateriaPrima._repo.inserisci(m)
        return m

    def carica_giacenza(self, quantita):
        if quantita <= 0:
            raise ValueError("La quantità deve essere maggiore di zero")
        self.giacenza += quantita
        self._repo.salva()

    def scarica_giacenza(self, quantita):
        """True se lo scarico è avvenuto, False se la giacenza non basta (nulla viene modificato)."""
        if quantita <= 0:
            raise ValueError("La quantità deve essere maggiore di zero")
        if self.giacenza < quantita:
            return False
        self.giacenza -= quantita
        self._repo.salva()
        return True

    def imposta_soglia(self, soglia):
        if soglia is None or soglia < 0:
            raise ValueError("La soglia deve essere un numero non negativo")
        self.soglia_sottoscorta = float(soglia)
        self._repo.salva()

    def is_sottoscorta(self):
        # Soglia non impostata: nessun alert (UC AlertSottoscorta, sequenza alternativa A1)
        return self.soglia_sottoscorta is not None and self.giacenza < self.soglia_sottoscorta

    def get_info_materia_prima(self):
        return {**self.to_dict(), "stato": self.stato.value}

    @staticmethod
    def ricerca_materia_prima(materia_id):
        return MateriaPrima._repo.get(materia_id)

    def rimuovi_materia_prima(self):
        from sistema_produzione.distinta_base import DistintaBase
        if any(d.contiene_materia_prima(self) for d in DistintaBase.elenco()):
            raise ValueError("Materia prima usata in una Distinta Base: impossibile eliminarla")
        self._repo.rimuovi(self)
        return True

    # ---------- aiuti ----------
    def modifica(self, nome, unita_misura):
        if not nome.strip() or not unita_misura.strip():
            raise ValueError("Nome e unità di misura sono obbligatori")
        self.nome, self.unita_misura = nome.strip(), unita_misura.strip()
        self._repo.salva()

    @staticmethod
    def elenco():
        return MateriaPrima._repo.tutti()

    @property
    def stato(self):
        if self.giacenza <= 0:
            return StatoMateria.ESAURITO
        return StatoMateria.SOTTOSCORTA if self.is_sottoscorta() else StatoMateria.IN_STOCK
