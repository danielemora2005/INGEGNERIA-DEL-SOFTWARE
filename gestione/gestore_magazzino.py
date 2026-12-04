"""Magazzino, materie prime, prodotti finiti e distinte base.

RF3 carico, RF4 CRUD materie prime, RF5 soglia, RF6 distinta base, RF7 verifica sottoscorta,
RF13 scarico automatico, RF16 CRUD prodotti finiti.
"""
from datetime import datetime

from store import Store
from sistema_produzione.materia_prima import MateriaPrima
from sistema_produzione.distinta_base import ProdottoFinito, DistintaBase
from gestione.gestore_avvisi import GestoreAvvisi


class GestoreMagazzino:
    # ---------- materie prime (RF4) ----------
    @staticmethod
    def materie_prime():
        return MateriaPrima.elenco()

    @staticmethod
    def aggiungi_materia_prima(nome, unita_misura, giacenza=0.0):
        m = MateriaPrima.aggiungi_materia_prima(nome, unita_misura, giacenza)
        GestoreMagazzino.verifica_sottoscorta(m)
        return m

    @staticmethod
    def modifica_materia_prima(materia_prima, nome, unita_misura):
        materia_prima.modifica(nome, unita_misura)
        return True

    @staticmethod
    def elimina_materia_prima(materia_prima):
        return materia_prima.rimuovi_materia_prima()

    # ---------- carico (RF3) e soglia (RF5) ----------
    @staticmethod
    def carico_materia_prima(materia_prima, quantita):
        materia_prima.carica_giacenza(quantita)
        return True

    @staticmethod
    def imposta_sottoscorta(materia_prima, soglia):
        materia_prima.imposta_soglia(soglia)
        GestoreMagazzino.verifica_sottoscorta(materia_prima)

    # ---------- alert (RF7) ----------
    @staticmethod
    def verifica_sottoscorta(materia_prima):
        """True (e avviso generato) se la materia è sotto soglia."""
        if materia_prima.is_sottoscorta():
            GestoreAvvisi.genera_avviso(materia_prima)
            return True
        return False

    # ---------- prodotti finiti (RF16) e distinte base (RF6) ----------
    @staticmethod
    def prodotti_finiti():
        return ProdottoFinito.elenco()

    @staticmethod
    def aggiungi_prodotto_finito(nome, descrizione=""):
        return ProdottoFinito.aggiungi_prodotto_finito(nome, descrizione)

    @staticmethod
    def modifica_prodotto_finito(prodotto_finito, nome, descrizione=""):
        prodotto_finito.modifica_prodotto_finito(nome, descrizione)
        return True

    @staticmethod
    def elimina_prodotto_finito(prodotto_finito):
        """Bloccata se il prodotto è usato in un ordine; la sua Distinta Base viene eliminata con lui."""
        return prodotto_finito.rimuovi_prodotto()

    @staticmethod
    def crea_distinta_base(prodotto_finito, righe):
        """righe: lista di (MateriaPrima, quantità per 1 unità). Sostituisce l'eventuale distinta esistente."""
        return DistintaBase.aggiungi_distinta_base(prodotto_finito, righe)

    # ---------- scarico automatico (RF13) ----------
    @staticmethod
    def fabbisogno(prodotto_finito, quantita):
        """{MateriaPrima.id: quantità totale} = quantità unitaria x quantità ordine."""
        d = prodotto_finito.distinta_base
        if d is None:
            raise ValueError("Il prodotto non possiede una Distinta Base")
        return {r.materia_prima_id: r.quantita * quantita for r in d.righe}

    @staticmethod
    def scarico_automatico(ordine):
        """Tutto o niente: se manca anche una sola materia non viene scaricato nulla (ValueError)."""
        necessario = GestoreMagazzino.fabbisogno(ordine.prodotto, ordine.quantita)
        materie = {mid: MateriaPrima.ricerca_materia_prima(mid) for mid in necessario}
        mancanti = [materie[mid].nome for mid, q in necessario.items() if materie[mid].giacenza < q]
        if mancanti:
            raise ValueError("Giacenza insufficiente per: " + ", ".join(mancanti))
        quando = datetime.now().isoformat(timespec="seconds")
        registro = Store.corrente().carica("consumi")
        for mid, q in necessario.items():
            materie[mid].scarica_giacenza(q)
            registro.append({"data": quando, "ordine_id": ordine.id, "materia_id": mid, "quantita": q})
        Store.corrente().salva("consumi", registro)
        for m in materie.values():  # al massimo un avviso per materia
            GestoreMagazzino.verifica_sottoscorta(m)
        return True

    @staticmethod
    def consumi():
        """Registro degli scarichi (alimenta le statistiche)."""
        return Store.corrente().carica("consumi")
