"""RF15 / RNF6: backup dei dati, automatico ogni giorno alle 23:00.

L'attore 'Tempo' del caso d'uso è realizzato dal QTimer della MainWindow, che chiama periodicamente
controlla_e_esegui(). La logica di pianificazione sta qui (e non nella GUI) così si può testare senza interfaccia.
I metodi copia_dati_* (diagramma 7.3) copiano ciascuno i file di una parte dei dati nella cartella del backup.
"""
import os
import shutil
from datetime import datetime, time, timedelta

from store import Store

ORA_BACKUP = time(23, 0)


class GestoreBackup:
    _destinazione = None  # cartella del backup in corso

    @staticmethod
    def _cartella():
        return os.path.join(Store.corrente().dir, "backups")

    # ---------- registro dei backup ----------
    @staticmethod
    def registro():
        return Store.corrente().carica("backup_log")

    @staticmethod
    def _registra(quando, esito, dettaglio=""):
        log = GestoreBackup.registro()
        log.append({"data": quando.isoformat(timespec="seconds"), "esito": esito, "dettaglio": dettaglio})
        Store.corrente().salva("backup_log", log)

    @staticmethod
    def elenco():
        c = GestoreBackup._cartella()
        return sorted(d for d in os.listdir(c) if os.path.isdir(os.path.join(c, d)))

    # ---------- copia dei dati (un metodo per area, come nel diagramma) ----------
    @staticmethod
    def _copia(*nomi):
        for nome in nomi:
            sorgente = Store.corrente().path(nome)
            if os.path.exists(sorgente):
                shutil.copy2(sorgente, GestoreBackup._destinazione)
        return True

    @staticmethod
    def copia_dati_utenti():
        return GestoreBackup._copia("utenti")

    @staticmethod
    def copia_dati_materie_prime():
        return GestoreBackup._copia("materie_prime", "avvisi", "consumi")

    @staticmethod
    def copia_dati_distinta_base():
        return GestoreBackup._copia("prodotti_finiti", "distinte_base")

    @staticmethod
    def copia_dati_macchinari():
        return GestoreBackup._copia("macchinari")

    @staticmethod
    def copia_dati_ordini():
        return GestoreBackup._copia("ordini")

    # ---------- esecuzione ----------
    @staticmethod
    def effettua_backup(quando=None):
        """Esegue il backup. Ritorna il percorso della cartella, o None se la copia fallisce."""
        quando = quando or datetime.now()
        dest = os.path.join(GestoreBackup._cartella(), quando.strftime("%Y%m%d_%H%M%S"))
        try:
            os.makedirs(dest, exist_ok=True)
            GestoreBackup._destinazione = dest
            GestoreBackup.copia_dati_utenti()
            GestoreBackup.copia_dati_materie_prime()
            GestoreBackup.copia_dati_distinta_base()
            GestoreBackup.copia_dati_macchinari()
            GestoreBackup.copia_dati_ordini()
        except OSError as e:  # es. spazio disco insufficiente: si registra e si ritenta alla scadenza successiva
            GestoreBackup._registra(quando, "errore", str(e))
            return None
        GestoreBackup._registra(quando, "ok", dest)
        return dest

    @staticmethod
    def ripristina(nome_backup):
        """Copia i file del backup nella cartella dati. Poi chiamare gestione.ricarica()."""
        src = os.path.join(GestoreBackup._cartella(), nome_backup)
        if not os.path.isdir(src):
            raise ValueError("Backup inesistente")
        for f in os.listdir(src):
            shutil.copy2(os.path.join(src, f), Store.corrente().dir)

    # ---------- pianificazione (RNF6) ----------
    @staticmethod
    def ultima_scadenza(adesso):
        s = datetime.combine(adesso.date(), ORA_BACKUP)
        return s if s <= adesso else s - timedelta(days=1)

    @staticmethod
    def prossima_scadenza(adesso):
        return GestoreBackup.ultima_scadenza(adesso) + timedelta(days=1)

    @staticmethod
    def controlla_e_esegui(adesso=None):
        """Esegue il backup se per l'ultima scadenza delle 23:00 non c'è ancora stato alcun tentativo."""
        adesso = adesso or datetime.now()
        scadenza = GestoreBackup.ultima_scadenza(adesso)
        if any(datetime.fromisoformat(r["data"]) >= scadenza for r in GestoreBackup.registro()):
            return None
        return GestoreBackup.effettua_backup(adesso)
