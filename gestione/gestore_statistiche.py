"""RF14: statistiche aggregate su consumi e ordini completati.

Gli estremi dell'intervallo sono inclusi e vengono confrontati come giorni (accettano date o datetime).
"""
from collections import Counter
from datetime import datetime

from sistema_produzione.materia_prima import MateriaPrima
from sistema_produzione.distinta_base import ProdottoFinito
from sistema_produzione.ordine_produzione import OrdineProduzione, StatoOrdine
from gestione.gestore_magazzino import GestoreMagazzino


def _giorno(x):
    return x.date() if isinstance(x, datetime) else x


def _nel_periodo(iso, dal, al):
    g = datetime.fromisoformat(iso).date()
    return (dal is None or g >= _giorno(dal)) and (al is None or g <= _giorno(al))


class GestoreStatistiche:
    @staticmethod
    def consumo_materie_prime(dal=None, al=None):
        """{nome materia: quantità consumata} nel periodo."""
        tot = Counter()
        for c in GestoreMagazzino.consumi():
            if _nel_periodo(c["data"], dal, al):
                m = MateriaPrima.ricerca_materia_prima(c["materia_id"])
                tot[m.nome if m else f"#{c['materia_id']}"] += c["quantita"]
        return dict(tot)

    @staticmethod
    def _completati(dal, al):
        return [o for o in OrdineProduzione.elenco()
                if o.stato == StatoOrdine.COMPLETATO and o.completato_il and _nel_periodo(o.completato_il, dal, al)]

    @staticmethod
    def ordini_completati(dal=None, al=None):
        return len(GestoreStatistiche._completati(dal, al))

    @staticmethod
    def pezzi_per_prodotto(dal=None, al=None):
        tot = Counter()
        for o in GestoreStatistiche._completati(dal, al):
            p = ProdottoFinito.ricerca_prodotto_finito(o.prodotto_id)
            tot[p.nome if p else f"#{o.prodotto_id}"] += o.quantita
        return dict(tot)

    @staticmethod
    def assembla_dati_consumi(dal=None, al=None):
        """Report testuale (CSV con ';') dei consumi, pronto per essere salvato o stampato."""
        righe = ["Materia prima;Consumo"]
        righe += [f"{n};{q:g}" for n, q in GestoreStatistiche.consumo_materie_prime(dal, al).items()]
        return "\n".join(righe)

    @staticmethod
    def assembla_dati_ordini(dal=None, al=None):
        """Report testuale (CSV con ';') degli ordini completati."""
        righe = ["ID;Prodotto;Quantità;Completato il"]
        for o in GestoreStatistiche._completati(dal, al):
            p = o.prodotto
            righe.append(f"{o.id};{p.nome if p else '-'};{o.quantita};{o.completato_il}")
        return "\n".join(righe)
