"""Gestione degli avvisi di sottoscorta (RF7)."""
from sistema_produzione.avviso_sottoscorta import AvvisoSottoscorta


class GestoreAvvisi:
    _ascoltatori = []  # callback chiamate alla creazione di un avviso (pattern Observer)

    @staticmethod
    def iscrivi(callback):
        GestoreAvvisi._ascoltatori.append(callback)

    @staticmethod
    def avvisi():
        return AvvisoSottoscorta.elenco()

    @staticmethod
    def avvisi_non_letti():
        return AvvisoSottoscorta.avvisi_non_letti()

    @staticmethod
    def genera_avviso(materia_prima):
        """Crea l'avviso. Ne tiene uno solo 'aperto' per materia (in quel caso ritorna None)."""
        if any(a.materia_prima_id == materia_prima.id for a in AvvisoSottoscorta.avvisi_non_letti()):
            return None
        a = AvvisoSottoscorta.aggiungi_avviso(materia_prima)
        for cb in GestoreAvvisi._ascoltatori:
            cb(a)
        return a

    @staticmethod
    def segna_come_letto(avviso):
        avviso.segna_come_letto()
