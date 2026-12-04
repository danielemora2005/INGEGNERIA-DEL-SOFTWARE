"""Ordini di produzione (RF9-RF13)."""
from sistema_produzione.ordine_produzione import OrdineProduzione, StatoOrdine
from sistema_produzione.utente import Ruolo
from gestione.gestore_utenti import GestoreUtenti
from gestione.gestore_magazzino import GestoreMagazzino


class GestoreOrdini:
    # ---------- query ----------
    @staticmethod
    def ordini(stato=None):
        return [o for o in OrdineProduzione.elenco() if stato is None or o.stato == stato]

    @staticmethod
    def ordini_in_coda():
        """RF10: ordini Da Iniziare ordinati per data di consegna."""
        return OrdineProduzione.ordini_in_coda()

    @staticmethod
    def ordini_operatore(operatore):
        """Ordini presi in carico dall'operatore e non ancora completati, per data di consegna."""
        return sorted(operatore.get_ordini_in_carico(), key=lambda o: o.data_consegna)

    @staticmethod
    def stati_ammissibili(ordine):
        return ordine.stati_ammissibili()

    # ---------- RF9: inserimento ----------
    @staticmethod
    def crea_ordine(prodotto_finito, quantita, data_consegna):
        return OrdineProduzione.aggiungi_ordine(prodotto_finito, quantita, data_consegna)

    @staticmethod
    def elimina_ordine(ordine):
        return ordine.rimuovi_ordine()

    # ---------- RF11: presa in carico ----------
    @staticmethod
    def prendi_in_carico(ordine, operatore, macchinario):
        return ordine.prendi_in_carico(operatore, macchinario)

    # ---------- RF12 + RF13: avanzamento e scarico ----------
    @staticmethod
    def avanza_stato(ordine, nuovo_stato):
        nuovo_stato = StatoOrdine(nuovo_stato)
        sessione = GestoreUtenti.user_session
        if sessione is not None and sessione.ruolo == Ruolo.OPERATORE.value and ordine.operatore_id != sessione.id:
            raise ValueError("L'ordine non è stato preso in carico da questo operatore")
        if nuovo_stato not in ordine.stati_ammissibili():  # prima la transizione, poi gli effetti collaterali
            raise ValueError(f"Transizione non ammessa: {ordine.stato.value} -> {nuovo_stato.value}")
        if nuovo_stato == StatoOrdine.COMPLETATO:
            # Se la giacenza è insufficiente solleva ValueError PRIMA di cambiare stato: l'ordine resta
            # nello stato precedente (UC ScaricoAutomatico, sequenza alternativa A1).
            GestoreMagazzino.scarico_automatico(ordine)
        return ordine.avanza_stato(nuovo_stato)
