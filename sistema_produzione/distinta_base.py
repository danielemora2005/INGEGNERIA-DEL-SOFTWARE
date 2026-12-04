"""ProdottoFinito, DistintaBase e RigaDistinta (diagramma 7.4)."""
from store import Repository


class RigaDistinta:
    """Una riga della distinta: quantità di una materia prima per UNA unità di prodotto."""

    def __init__(self, materia_prima_id, quantita):
        self.materia_prima_id, self.quantita = materia_prima_id, quantita

    @property
    def materia_prima(self):
        from sistema_produzione.materia_prima import MateriaPrima
        return MateriaPrima.ricerca_materia_prima(self.materia_prima_id)

    def get_materia_prima(self):
        return self.materia_prima

    def get_quantita(self):
        return self.quantita

    def to_dict(self):
        return {"materia_prima_id": self.materia_prima_id, "quantita": self.quantita}


class DistintaBase:
    _repo = Repository("distinte_base", lambda d: DistintaBase.from_dict(d))

    def __init__(self, id, prodotto_id, righe=None):
        self.id, self.prodotto_id, self.righe = id, prodotto_id, righe or []

    @property
    def prodotto(self):
        return ProdottoFinito.ricerca_prodotto_finito(self.prodotto_id)

    def to_dict(self):
        return {"id": self.id, "prodotto_id": self.prodotto_id, "righe": [r.to_dict() for r in self.righe]}

    @staticmethod
    def from_dict(d):
        return DistintaBase(d["id"], d["prodotto_id"], [RigaDistinta(**r) for r in d["righe"]])

    # ---------- metodi del diagramma ----------
    @staticmethod
    def aggiungi_distinta_base(prodotto, righe):
        """righe: lista di (MateriaPrima, quantità per unità). Se il prodotto ha già una distinta la sostituisce."""
        from sistema_produzione.materia_prima import MateriaPrima
        if not righe:
            raise ValueError("La distinta deve contenere almeno una materia prima")
        viste = set()
        for materia, q in righe:
            if materia is None or MateriaPrima.ricerca_materia_prima(materia.id) is None:
                raise ValueError("Materia prima non presente in anagrafica")
            if materia.id in viste:
                raise ValueError("Materia prima duplicata nella distinta")
            if q <= 0:
                raise ValueError("Le quantità devono essere maggiori di zero")
            viste.add(materia.id)
        d = prodotto.distinta_base
        if d is None:
            d = DistintaBase(DistintaBase._repo.nuovo_id(), prodotto.id)
        d.righe = [RigaDistinta(m.id, q) for m, q in righe]
        DistintaBase._repo.inserisci(d)
        prodotto.associa_distinta_base(d)
        return d

    def aggiungi_riga(self, materia_prima, quantita):
        if quantita <= 0:
            raise ValueError("Le quantità devono essere maggiori di zero")
        if self.contiene_materia_prima(materia_prima):
            raise ValueError("Materia prima duplicata nella distinta")
        self.righe.append(RigaDistinta(materia_prima.id, quantita))
        self._repo.salva()

    def contiene_materia_prima(self, materia_prima):
        return any(r.materia_prima_id == materia_prima.id for r in self.righe)

    def preleva_righe(self):
        return list(self.righe)

    def rimuovi_riga_distinta(self, materia_prima=None):
        """Rimuove la riga della materia indicata (o l'ultima, se non indicata)."""
        if not self.righe:
            return
        if materia_prima is None:
            self.righe.pop()
        else:
            self.righe = [r for r in self.righe if r.materia_prima_id != materia_prima.id]
        self._repo.salva()

    @staticmethod
    def elenco():
        return DistintaBase._repo.tutti()


class ProdottoFinito:
    _repo = Repository("prodotti_finiti", lambda d: ProdottoFinito(**d))

    def __init__(self, id, nome, descrizione="", distinta_base_id=None):
        self.id, self.nome, self.descrizione = id, nome, descrizione
        self.distinta_base_id = distinta_base_id

    @property
    def distinta_base(self):
        return None if self.distinta_base_id is None else DistintaBase._repo.get(self.distinta_base_id)

    def to_dict(self):
        return {"id": self.id, "nome": self.nome, "descrizione": self.descrizione,
                "distinta_base_id": self.distinta_base_id}

    # ---------- metodi del diagramma ----------
    @staticmethod
    def aggiungi_prodotto_finito(nome, descrizione=""):
        if not nome.strip():
            raise ValueError("Il nome del prodotto è obbligatorio")
        p = ProdottoFinito(ProdottoFinito._repo.nuovo_id(), nome.strip(), descrizione.strip())
        ProdottoFinito._repo.inserisci(p)
        return p

    def modifica_prodotto_finito(self, nome, descrizione=""):
        if not nome.strip():
            raise ValueError("Il nome del prodotto è obbligatorio")
        self.nome, self.descrizione = nome.strip(), descrizione.strip()
        self._repo.salva()

    def associa_distinta_base(self, distinta):
        self.distinta_base_id = distinta.id
        self._repo.salva()

    def get_info_prodotto(self):
        return {"id": self.id, "nome": self.nome, "descrizione": self.descrizione,
                "ha_distinta_base": self.ha_distinta_base()}

    def ha_distinta_base(self):
        return self.distinta_base is not None

    @staticmethod
    def ricerca_prodotto_finito(prodotto_id):
        return ProdottoFinito._repo.get(prodotto_id)

    def rimuovi_prodotto(self):
        from sistema_produzione.ordine_produzione import OrdineProduzione
        if any(o.prodotto_id == self.id for o in OrdineProduzione.elenco()):
            raise ValueError("Il prodotto è usato in alcuni ordini: impossibile eliminarlo")
        d = self.distinta_base
        if d is not None:
            DistintaBase._repo.rimuovi(d)
        self._repo.rimuovi(self)
        return True

    @staticmethod
    def elenco():
        return ProdottoFinito._repo.tutti()
