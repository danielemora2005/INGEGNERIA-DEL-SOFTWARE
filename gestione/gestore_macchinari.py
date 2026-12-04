"""RF8: gestione dei macchinari dell'officina."""
from sistema_produzione.macchinario import Macchinario, StatoMacchinario


class GestoreMacchinari:
    @staticmethod
    def macchinari():
        return Macchinario.elenco()

    @staticmethod
    def macchinari_disponibili():
        return [m for m in Macchinario.elenco() if m.stato == StatoMacchinario.DISPONIBILE]

    @staticmethod
    def aggiungi_macchinario(nome, tipologia):
        return Macchinario.aggiungi_macchinario(nome, tipologia)

    @staticmethod
    def modifica_macchinario(macchinario, nome, tipologia):
        macchinario.modifica_macchinario(nome, tipologia)
        return True

    @staticmethod
    def elimina_macchinario(macchinario):
        return macchinario.rimuovi_macchinario()

    @staticmethod
    def avvia_manutenzione(macchinario):
        macchinario.avvia_manutenzione()

    @staticmethod
    def termina_manutenzione(macchinario):
        macchinario.termina_manutenzione()
