"""RF1 (accesso), RF2 (CRUD account), RNF3 (password), RNF4 (email unica).

Come nel diagramma 7.3 la classe è "statica": stato di sessione e metodi sono a livello di classe.
Convenzione sugli esiti: i metodi che nel diagramma restituiscono boolean tornano True se l'operazione
riesce; in caso di errore di dominio sollevano ValueError con un messaggio leggibile (la GUI lo mostra).
"""
import re

from sistema_produzione.utente import Utente, Ruolo
from amministrazione.amministratore import Amministratore

RUOLI_CREABILI = (Ruolo.SEGRETARIA.value, Ruolo.OPERATORE.value)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ADMIN_EMAIL = "admin@mes.it"
ADMIN_PASSWORD = "Admin1234"


class GestoreUtenti:
    is_logged = False
    ruolo = None
    user_session = None

    # ---------- avvio ----------
    @staticmethod
    def assicura_amministratore():
        """Primo avvio: se non esiste alcun amministratore ne crea uno iniziale."""
        if not Utente.elenco(Ruolo.ADMIN.value):
            Amministratore.aggiungi_amministratore("Admin", "Sistema", ADMIN_EMAIL, ADMIN_PASSWORD)

    @staticmethod
    def reset_sessione():
        GestoreUtenti.is_logged, GestoreUtenti.ruolo, GestoreUtenti.user_session = False, None, None

    @staticmethod
    def ricarica_sessione():
        """Dopo un ripristino dei dati ricollega la sessione all'oggetto aggiornato."""
        if GestoreUtenti.user_session is not None:
            GestoreUtenti.user_session = Utente.ricerca_utente_per_id(GestoreUtenti.user_session.id)

    # ---------- validazioni ----------
    @staticmethod
    def valida_password(password):
        """RNF3: almeno 8 caratteri alfanumerici."""
        return len(password) >= 8 and password.isascii() and password.isalnum()

    @staticmethod
    def email_disponibile(email, escludi=None):
        """RNF4: unicità email (confronto case-insensitive). `escludi` = utente che si sta modificando."""
        u = Utente.ricerca_utente(email)
        return u is None or (escludi is not None and u.id == escludi.id)

    @staticmethod
    def _valida_anagrafica(nome, cognome, email, escludi=None):
        if not nome.strip() or not cognome.strip():
            raise ValueError("Nome e cognome sono obbligatori")
        if not EMAIL_RE.match(email.strip()):
            raise ValueError("Indirizzo e-mail non valido")
        if not GestoreUtenti.email_disponibile(email, escludi):
            raise ValueError("Email già registrata")

    # ---------- l'amministratore che compie l'operazione ----------
    @staticmethod
    def _amministratore():
        s = GestoreUtenti.user_session
        if s is not None:
            if not isinstance(s, Amministratore):
                raise ValueError("Operazione riservata all'Amministratore")
            return s
        admin = next(iter(Utente.elenco(Ruolo.ADMIN.value)), None)  # uso da codice, senza sessione
        if admin is None:
            raise ValueError("Nessun amministratore presente")
        return admin

    # ---------- query ----------
    @staticmethod
    def lista(ruolo=None):
        return Utente.elenco(ruolo)

    @staticmethod
    def nome_di(utente):
        return utente.nome_completo if utente else "-"

    # ---------- autenticazione (RF1) ----------
    @staticmethod
    def login(email, password):
        u = Utente.ricerca_utente(email)
        if u is not None and u.verifica_password(password):
            GestoreUtenti.is_logged, GestoreUtenti.ruolo, GestoreUtenti.user_session = True, u.ruolo, u
            return True
        return False

    @staticmethod
    def logout():
        GestoreUtenti.reset_sessione()
        return True

    # ---------- CRUD account (RF2) ----------
    @staticmethod
    def crea_account(nome, cognome, email, password, ruolo):
        ruolo = getattr(ruolo, "value", ruolo)
        if ruolo not in RUOLI_CREABILI:
            raise ValueError("Si possono creare solo account di Segretarie e Operatori")
        admin = GestoreUtenti._amministratore()
        GestoreUtenti._valida_anagrafica(nome, cognome, email)
        if not GestoreUtenti.valida_password(password):
            raise ValueError("La password deve avere almeno 8 caratteri alfanumerici")
        return admin.crea_account(nome, cognome, email, password, ruolo)

    @staticmethod
    def modifica_account(utente, nome, cognome, email, password=None):
        admin = GestoreUtenti._amministratore()
        GestoreUtenti._valida_anagrafica(nome, cognome, email, escludi=utente)
        if password and not GestoreUtenti.valida_password(password):
            raise ValueError("La password deve avere almeno 8 caratteri alfanumerici")
        return admin.modifica_account(utente, nome, cognome, email, password)

    @staticmethod
    def elimina_account(utente):
        return GestoreUtenti._amministratore().elimina_account(utente)
