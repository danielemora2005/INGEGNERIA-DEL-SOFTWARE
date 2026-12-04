from datetime import datetime

from store import Repository


class AvvisoSottoscorta:
    _repo = Repository("avvisi", lambda d: AvvisoSottoscorta(**d))

    def __init__(self, id, materia_prima_id, data, letto=False):
        self.id, self.materia_prima_id = id, materia_prima_id
        self.data = datetime.fromisoformat(data) if isinstance(data, str) else data
        self.letto = letto

    @property
    def materia_prima(self):
        from sistema_produzione.materia_prima import MateriaPrima
        return MateriaPrima.ricerca_materia_prima(self.materia_prima_id)

    def to_dict(self):
        return {"id": self.id, "materia_prima_id": self.materia_prima_id,
                "data": self.data.isoformat(timespec="seconds"), "letto": self.letto}

    # ---------- metodi del diagramma ----------
    @staticmethod
    def aggiungi_avviso(materia_prima):
        a = AvvisoSottoscorta(AvvisoSottoscorta._repo.nuovo_id(), materia_prima.id, datetime.now())
        AvvisoSottoscorta._repo.inserisci(a)
        return a

    @staticmethod
    def avvisi_non_letti():
        return [a for a in AvvisoSottoscorta._repo.tutti() if not a.letto]

    def get_info_avviso(self):
        m = self.materia_prima
        return {**self.to_dict(), "materia": m.nome if m else None,
                "giacenza": m.giacenza if m else None, "soglia": m.soglia_sottoscorta if m else None}

    def segna_come_letto(self):
        self.letto = True
        self._repo.salva()

    # ---------- aiuti ----------
    @staticmethod
    def ricerca_avviso(avviso_id):
        return AvvisoSottoscorta._repo.get(avviso_id)

    @staticmethod
    def elenco():
        return AvvisoSottoscorta._repo.tutti()
