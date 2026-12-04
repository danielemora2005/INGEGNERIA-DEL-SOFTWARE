"""Package Amministrazione (diagramma 7.2).

L'Amministratore è un Utente con accesso completo: gestisce gli account di Segretarie e Operatori.
Non può essere creato dall'interfaccia (RF2 riguarda solo Operatori e Segretarie): ne esiste uno iniziale,
creato al primo avvio da GestoreUtenti.assicura_amministratore().
"""
from sistema_produzione.utente import Utente, Segretaria, Operatore, Ruolo


class Amministratore(Utente):
    RUOLO = Ruolo.ADMIN.value

    @staticmethod
    def aggiungi_amministratore(nome, cognome, email, password):
        return Amministratore.aggiungi_utente(nome, cognome, email, password)

    def crea_account(self, nome, cognome, email, password, ruolo):
        ruolo = getattr(ruolo, "value", ruolo)
        if ruolo == Ruolo.SEGRETARIA.value:
            return Segretaria.aggiungi_segretaria(nome, cognome, email, password)
        if ruolo == Ruolo.OPERATORE.value:
            return Operatore.aggiungi_operatore(nome, cognome, email, password)
        raise ValueError("Si possono creare solo account di Segretarie e Operatori")

    def elimina_account(self, utente):
        if utente.ruolo == Ruolo.ADMIN.value:
            raise ValueError("L'account amministratore non può essere eliminato")
        if isinstance(utente, Operatore) and utente.get_ordini_in_carico():
            # altrimenti l'ordine resterebbe senza operatore e il macchinario occupato per sempre
            raise ValueError("L'operatore ha ordini in lavorazione: impossibile eliminarlo")
        utente.rimuovi_utente()
        return True

    def modifica_account(self, utente, nome, cognome, email, password=None):
        utente.modifica_utente(nome, cognome, email, password)
        return True

    def get_info_amministratore(self):
        return self.get_info_utente()

    @staticmethod
    def ricerca_amministratore(email):
        u = Utente.ricerca_utente(email)
        return u if isinstance(u, Amministratore) else None
