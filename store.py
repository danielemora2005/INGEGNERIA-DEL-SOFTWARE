"""Persistenza su file JSON.

* `Store`      : cartella dati corrente (un file .json per entità). È "globale" come i gestori statici
                 del diagramma 7.3: `Store.apri(cartella)` la seleziona, `Store.ricarica()` invalida le cache.
* `Repository` : tabella in memoria di un'entità, sincronizzata con il suo file. Le entità la usano per
                 `aggiungi_*`, `ricerca_*`, `rimuovi_*` (i metodi statici dei diagrammi di progettazione).

La scrittura è atomica (file temporaneo + os.replace): un crash non lascia file corrotti.
"""
import json
import os


class Store:
    attuale = None
    generazione = 0  # incrementata a ogni apri()/ricarica(): le Repository ricaricano i dati da disco

    def __init__(self, data_dir="data"):
        self.dir = os.path.abspath(data_dir)
        os.makedirs(os.path.join(self.dir, "backups"), exist_ok=True)

    @classmethod
    def apri(cls, data_dir="data"):
        cls.attuale = cls(data_dir)
        cls.generazione += 1
        return cls.attuale

    @classmethod
    def ricarica(cls):
        cls.generazione += 1

    @classmethod
    def corrente(cls):
        if cls.attuale is None:
            raise RuntimeError("Archivio dati non aperto: chiamare Store.apri(cartella)")
        return cls.attuale

    def path(self, nome):
        return os.path.join(self.dir, f"{nome}.json")

    def carica(self, nome):
        try:
            with open(self.path(nome), encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def salva(self, nome, dati):
        tmp = self.path(nome) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dati, f, indent=2, ensure_ascii=False)
        os.replace(tmp, self.path(nome))


class Repository:
    """Insieme degli oggetti di un'entità, caricato in modo lazy dal file JSON."""

    def __init__(self, nome, da_dict):
        self.nome, self.da_dict = nome, da_dict
        self._elementi, self._gen = {}, -1

    def _assicura(self):
        if self._gen != Store.generazione:
            self._elementi = {}
            for d in Store.corrente().carica(self.nome):
                o = self.da_dict(d)
                self._elementi[o.id] = o
            self._gen = Store.generazione

    def tutti(self):
        self._assicura()
        return sorted(self._elementi.values(), key=lambda o: o.id)

    def get(self, oggetto_id):
        self._assicura()
        return self._elementi.get(oggetto_id)

    def nuovo_id(self):
        self._assicura()
        return max(self._elementi, default=0) + 1

    def inserisci(self, oggetto):
        self._assicura()
        self._elementi[oggetto.id] = oggetto
        self.salva()

    def rimuovi(self, oggetto):
        self._assicura()
        self._elementi.pop(oggetto.id, None)
        self.salva()

    def salva(self):
        self._assicura()
        Store.corrente().salva(self.nome, [o.to_dict() for o in self.tutti()])
