"""Package Gestione: i Controller dell'architettura MVC (classi "statiche", diagramma 7.3)."""
from store import Store
from gestione.gestore_utenti import GestoreUtenti
from gestione.gestore_avvisi import GestoreAvvisi
from gestione.gestore_magazzino import GestoreMagazzino
from gestione.gestore_macchinari import GestoreMacchinari
from gestione.gestore_ordini import GestoreOrdini
from gestione.gestore_statistiche import GestoreStatistiche
from gestione.gestore_backup import GestoreBackup

__all__ = ["Store", "avvia", "ricarica", "GestoreUtenti", "GestoreAvvisi", "GestoreMagazzino",
           "GestoreMacchinari", "GestoreOrdini", "GestoreStatistiche", "GestoreBackup"]


def avvia(data_dir="data"):
    """Apre l'archivio dati, azzera la sessione e crea l'amministratore iniziale se serve."""
    Store.apri(data_dir)
    GestoreUtenti.reset_sessione()
    GestoreAvvisi._ascoltatori.clear()
    GestoreUtenti.assicura_amministratore()


def ricarica():
    """Rilegge i dati da disco (usato dopo il ripristino di un backup)."""
    Store.ricarica()
    GestoreUtenti.ricarica_sessione()
