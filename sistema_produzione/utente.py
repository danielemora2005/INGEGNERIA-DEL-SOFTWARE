"""Utente (classe astratta) e ruoli Segretaria / Operatore (diagramma 7.4)."""
import hashlib
import hmac
import os
from enum import Enum

from store import Repository


class Ruolo(str, Enum):
    ADMIN = "amministratore"
    SEGRETARIA = "segretaria"
    OPERATORE = "operatore"


def hash_password(password, salt=None):
    """PBKDF2-SHA256 con salt casuale. Formato salvato: 'salt$hash' (hex)."""
    salt = salt or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return f"{salt.hex()}${h.hex()}"


def verifica_hash(password, salvato):
    salt_hex, h_hex = salvato.split("$")
    atteso = hash_password(password, bytes.fromhex(salt_hex)).split("$")[1]
    return hmac.compare_digest(atteso, h_hex)


class Utente:
    """Classe astratta: gli utenti reali sono Segretaria, Operatore e Amministratore.
    Tutte le sottoclassi condividono lo stesso archivio (utenti.json)."""

    RUOLO = ""
    _classi = {}
    _repo = Repository("utenti", lambda d: Utente._da_dict(d))

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        if cls.RUOLO:
            Utente._classi[cls.RUOLO] = cls

    def __init__(self, id, nome, cognome, email, password, ruolo=None):
        self.id, self.nome, self.cognome, self.email = id, nome, cognome, email
        self.password = password  # hash, mai in chiaro
        self.ruolo = ruolo or self.RUOLO

    # ---------- serializzazione ----------
    @staticmethod
    def _da_dict(d):
        import amministrazione.amministratore  # noqa: F401  (registra la classe Amministratore)
        return Utente._classi.get(d["ruolo"], Utente)(**d)

    def to_dict(self):
        return {"id": self.id, "nome": self.nome, "cognome": self.cognome, "email": self.email,
                "password": self.password, "ruolo": self.ruolo}

    # ---------- metodi del diagramma ----------
    @classmethod
    def aggiungi_utente(cls, nome, cognome, email, password):
        if not cls.RUOLO:
            raise TypeError("Utente è astratta: usare Segretaria, Operatore o Amministratore")
        u = cls(cls._repo.nuovo_id(), nome.strip(), cognome.strip(), email.strip(), hash_password(password))
        cls._repo.inserisci(u)
        return u

    def get_info_utente(self):
        return {"id": self.id, "nome": self.nome, "cognome": self.cognome, "email": self.email, "ruolo": self.ruolo}

    def modifica_utente(self, nome, cognome, email, password=None):
        """Aggiorna i dati; una password vuota/None lascia invariata quella attuale."""
        self.nome, self.cognome, self.email = nome.strip(), cognome.strip(), email.strip()
        if password:
            self.password = hash_password(password)
        self._repo.salva()

    @staticmethod
    def ricerca_utente(email):
        e = email.strip().lower()
        return next((u for u in Utente._repo.tutti() if u.email.lower() == e), None)

    def rimuovi_utente(self):
        self._repo.rimuovi(self)

    # ---------- aiuti ----------
    @staticmethod
    def ricerca_utente_per_id(utente_id):
        return Utente._repo.get(utente_id)

    @staticmethod
    def elenco(ruolo=None):
        return [u for u in Utente._repo.tutti() if ruolo in (None, u.ruolo)]

    def verifica_password(self, password):
        return verifica_hash(password, self.password)

    @property
    def nome_completo(self):
        return f"{self.nome} {self.cognome}"


class Segretaria(Utente):
    RUOLO = Ruolo.SEGRETARIA.value

    @classmethod
    def aggiungi_segretaria(cls, nome, cognome, email, password):
        return cls.aggiungi_utente(nome, cognome, email, password)

    def get_info_segretaria(self):
        return self.get_info_utente()


class Operatore(Utente):
    RUOLO = Ruolo.OPERATORE.value

    @classmethod
    def aggiungi_operatore(cls, nome, cognome, email, password):
        return cls.aggiungi_utente(nome, cognome, email, password)

    def get_info_operatore(self):
        return self.get_info_utente()

    def get_ordini_in_carico(self):
        """Ordini presi in carico da questo operatore e non ancora completati."""
        from sistema_produzione.ordine_produzione import OrdineProduzione, StatoOrdine
        return [o for o in OrdineProduzione.elenco()
                if o.operatore_id == self.id and o.stato != StatoOrdine.COMPLETATO]

    @property
    def ordini_in_carico(self):
        return self.get_ordini_in_carico()
