"""Componenti grafici riusati da più View (tabelle, dialog, grafico, macchinari)."""
from PyQt6.QtCore import Qt, QDate, QRect
from PyQt6.QtGui import QPainter, QColor
from PyQt6.QtWidgets import (QAbstractItemView, QComboBox, QDateEdit, QDialog, QDialogButtonBox,
                             QDoubleSpinBox, QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit,
                             QMessageBox, QPushButton, QSpinBox, QTableWidget, QTableWidgetItem,
                             QStackedWidget, QVBoxLayout, QWidget)

from gestione import GestoreMacchinari
from sistema_produzione.macchinario import Macchinario
from view.stile import STATI, stile_chip


def crea_tabella(intestazioni):
    t = QTableWidget(0, len(intestazioni))
    t.setHorizontalHeaderLabels(intestazioni)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.horizontalHeader().setStretchLastSection(True)
    t.verticalHeader().setVisible(False)
    t.verticalHeader().setDefaultSectionSize(36)
    t.setAlternatingRowColors(True)
    t.setShowGrid(False)
    t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    return t


def _chip(testo):
    """Cella 'a pillola' colorata per stati e ruoli."""
    lbl = QLabel(testo)
    lbl.setStyleSheet(stile_chip(testo))
    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lbl.ensurePolished()
    lbl.setFixedSize(lbl.fontMetrics().horizontalAdvance(testo) + 36, 24)  # testo + padding laterale
    box = QWidget()
    lay = QHBoxLayout(box)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.addWidget(lbl, alignment=Qt.AlignmentFlag.AlignCenter)
    return box


def riempi(tabella, righe):
    """Riempie la tabella mantenendo la riga selezionata (se l'id esiste ancora)."""
    sel = id_selezionato(tabella)
    tabella.clearContents()  # rimuove anche le pillole della compilazione precedente
    tabella.setRowCount(len(righe))
    larghezze = {}
    for i, riga in enumerate(righe):
        for j, v in enumerate(riga):
            item = QTableWidgetItem("" if str(v) in STATI else str(v))
            item.setData(Qt.ItemDataRole.UserRole, str(v))
            tabella.setItem(i, j, item)
            if str(v) in STATI:  # stati e ruoli: etichetta colorata
                chip = _chip(str(v))
                tabella.setCellWidget(i, j, chip)
                larghezze[j] = max(larghezze.get(j, 0), chip.sizeHint().width() + 24)
        if sel is not None and str(riga[0]) == str(sel):
            tabella.selectRow(i)
    tabella.resizeColumnsToContents()
    for j, larg in larghezze.items():  # le colonne con pillole non sono misurate da resizeColumnsToContents
        tabella.setColumnWidth(j, max(tabella.columnWidth(j), larg))


def id_selezionato(tabella):
    r = tabella.currentRow()
    if r < 0 or tabella.item(r, 0) is None:
        return None
    try:
        return int(tabella.item(r, 0).text())
    except ValueError:
        return None


def esegui(parent, azione, ok=None):
    """Esegue un'azione del controller: gli errori di dominio (ValueError) diventano un avviso."""
    try:
        azione()
    except ValueError as e:
        QMessageBox.warning(parent, "Operazione non riuscita", str(e))
        return False
    if ok:
        QMessageBox.information(parent, "Operazione completata", ok)
    return True


def serve_selezione(parent, tabella, cosa="un elemento"):
    i = id_selezionato(tabella)
    if i is None:
        QMessageBox.information(parent, "Selezione", f"Seleziona prima {cosa} dalla tabella.")
    return i


def conferma(parent, testo):
    return QMessageBox.question(parent, "Conferma", testo) == QMessageBox.StandardButton.Yes


PRIMARI = ("Nuov", "Crea", "Prendi", "Esegui", "Aggiorna stato", "Aggiorna")


def bottoni(*coppie):
    """Riga di pulsanti: bottoni(("Testo", slot), ...). Lo stile dipende dal testo:
    azioni di creazione = blu, eliminazioni = rosso, il resto = neutro."""
    riga = QHBoxLayout()
    riga.setSpacing(8)
    for testo, slot in coppie:
        b = QPushButton(testo)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        if testo.startswith("Elimina"):
            b.setProperty("variante", "pericolo")
        elif testo.startswith(PRIMARI):
            b.setProperty("variante", "primario")
        b.clicked.connect(lambda _=False, s=slot: s())
        riga.addWidget(b)
    riga.addStretch()
    return riga


def crea_pagina(titolo, sottotitolo=""):
    """Pagina con titolo grande e sottotitolo; ritorna (widget, layout) in cui aggiungere il contenuto."""
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(12)
    t = QLabel(titolo)
    t.setObjectName("titoloPagina")
    lay.addWidget(t)
    if sottotitolo:
        s = QLabel(sottotitolo)
        s.setObjectName("sottotitolo")
        lay.addWidget(s)
    return w, lay


class VistaPagine(QWidget):
    """Base delle dashboard: contiene le pagine; la navigazione sta nella Sidebar della MainWindow.

    Le sottoclassi dichiarano VOCI = [(titolo, nome_icona), ...] e aggiungono una pagina per voce.
    """

    VOCI = []

    def __init__(self):
        super().__init__()
        self.pagine = QStackedWidget()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 22, 28, 22)
        lay.addWidget(self.pagine)

    def aggiungi(self, widget):
        self.pagine.addWidget(widget)

    def mostra(self, indice):
        self.pagine.setCurrentIndex(indice)
        self.refresh()

    def badge(self):
        """{indice voce: numero} da mostrare accanto alle voci del menu."""
        return {}

    def refresh(self):
        pass


def sezione(testo):
    l = QLabel(testo)
    l.setObjectName("sezione")
    return l


def nota(testo=""):
    l = QLabel(testo)
    l.setObjectName("nota")
    l.setWordWrap(True)
    return l


class Card(QFrame):
    """Scheda-riepilogo: titolo piccolo + numero grande colorato."""

    def __init__(self, titolo, valore="0", colore="#2563eb"):
        super().__init__()
        self.setObjectName("card")
        self.lbl_titolo = QLabel(titolo)
        self.lbl_titolo.setObjectName("cardTitolo")
        self.lbl_valore = QLabel(str(valore))
        self.lbl_valore.setObjectName("cardValore")
        self.lbl_valore.setStyleSheet(f"color: {colore};")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(2)
        lay.addWidget(self.lbl_titolo)
        lay.addWidget(self.lbl_valore)

    def imposta(self, valore):
        self.lbl_valore.setText(str(valore))


def riga_cards(*cards):
    r = QHBoxLayout()
    r.setSpacing(12)
    for c in cards:
        r.addWidget(c)
    return r


# ---------- dialog generico a campi ----------
def testo(default="", password=False):
    w = QLineEdit(default)
    if password:
        w.setEchoMode(QLineEdit.EchoMode.Password)
    return w


def intero(minimo=1, massimo=1_000_000, default=1):
    w = QSpinBox()
    w.setRange(minimo, massimo)
    w.setValue(default)
    return w


def decimale(minimo=0.0, massimo=1e9, default=0.0):
    w = QDoubleSpinBox()
    w.setRange(minimo, massimo)
    w.setDecimals(2)
    w.setValue(default)
    return w


def data(default=None):
    w = QDateEdit(default or QDate.currentDate())
    w.setCalendarPopup(True)
    return w


def combo(voci):
    """voci: lista di (testo, valore)."""
    w = QComboBox()
    for t, v in voci:
        w.addItem(t, v)
    return w


def _valore(w):
    if isinstance(w, QLineEdit):
        return w.text().strip()
    if isinstance(w, (QSpinBox, QDoubleSpinBox)):
        return w.value()
    if isinstance(w, QDateEdit):
        return w.date().toPyDate()
    if isinstance(w, QComboBox):
        return w.currentData()
    return None


def chiedi(parent, titolo, campi):
    """campi: lista di (chiave, etichetta, widget). Ritorna dict dei valori o None se annullato."""
    d = QDialog(parent)
    d.setWindowTitle(titolo)
    form = QFormLayout()
    for _, etichetta, w in campi:
        form.addRow(etichetta, w)
    box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    box.accepted.connect(d.accept)
    box.rejected.connect(d.reject)
    lay = QVBoxLayout(d)
    lay.setContentsMargins(20, 20, 20, 16)
    form.setVerticalSpacing(10)
    lay.addLayout(form)
    lay.addSpacing(8)
    lay.addWidget(box)
    d.setMinimumWidth(380)
    if d.exec() != QDialog.DialogCode.Accepted:
        return None
    return {k: _valore(w) for k, _, w in campi}


# ---------- grafico a barre ----------
PALETTE = ["#2563eb", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4"]


class GraficoBarre(QWidget):
    def __init__(self, titolo=""):
        super().__init__()
        self.titolo, self.dati = titolo, {}
        self.setMinimumHeight(200)

    def imposta(self, dati):
        self.dati = dati
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        scuro, chiaro = QColor("#0f172a"), QColor("#64748b")
        f = p.font()
        f.setBold(True)
        p.setFont(f)
        p.setPen(scuro)
        p.drawText(8, 18, self.titolo)
        f.setBold(False)
        p.setFont(f)
        if not self.dati:
            p.setPen(chiaro)
            p.drawText(8, 48, "Nessun dato nel periodo selezionato")
            return
        massimo = max(self.dati.values()) or 1
        n, spazio = len(self.dati), 16
        base, alto = self.height() - 30, 44
        larg = max(24, min(90, (self.width() - 2 * spazio) // n - spazio))
        for i, (nome, val) in enumerate(self.dati.items()):
            x = spazio + i * (larg + spazio)
            h = max(3, int((base - alto - 20) * val / massimo))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(PALETTE[i % len(PALETTE)]))
            p.drawRoundedRect(x, base - h, larg, h, 5, 5)
            p.setPen(scuro)
            p.drawText(QRect(x - 10, base - h - 20, larg + 20, 16), Qt.AlignmentFlag.AlignCenter, f"{val:g}")
            p.setPen(chiaro)
            etichetta = p.fontMetrics().elidedText(nome, Qt.TextElideMode.ElideRight, larg + spazio - 4)
            p.drawText(QRect(x - spazio // 2 + 2, base + 6, larg + spazio - 4, 16), Qt.AlignmentFlag.AlignCenter, etichetta)
        p.setPen(QColor("#cbd5e1"))
        p.drawLine(8, base, self.width() - 8, base)


# ---------- gestione macchinari (RF8): usata da Amministratore e Segretaria ----------
class MacchinariWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.tab = crea_tabella(["ID", "Nome", "Tipologia", "Stato"])
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(10)
        lay.addWidget(self.tab)
        lay.addLayout(bottoni(("Nuovo", self.nuovo), ("Modifica", self.modifica), ("Elimina", self.elimina),
                              ("Avvia manutenzione", self.manutenzione), ("Fine manutenzione", self.fine_manutenzione)))
        self.refresh()

    def refresh(self):
        riempi(self.tab, [(m.id, m.nome, m.tipologia, m.stato.value) for m in GestoreMacchinari.macchinari()])

    def _selezionato(self):
        i = serve_selezione(self, self.tab, "un macchinario")
        return None if i is None else Macchinario.ricerca_macchinario(i)

    def nuovo(self):
        v = chiedi(self, "Nuovo macchinario", [("n", "Nome", testo()), ("t", "Tipologia", testo())])
        if v and esegui(self, lambda: GestoreMacchinari.aggiungi_macchinario(v["n"], v["t"])):
            self.refresh()

    def modifica(self):
        m = self._selezionato()
        if m is None:
            return
        v = chiedi(self, "Modifica macchinario", [("n", "Nome", testo(m.nome)), ("t", "Tipologia", testo(m.tipologia))])
        if v and esegui(self, lambda: GestoreMacchinari.modifica_macchinario(m, v["n"], v["t"])):
            self.refresh()

    def elimina(self):
        m = self._selezionato()
        if m is not None and conferma(self, "Eliminare il macchinario selezionato?"):
            if esegui(self, lambda: GestoreMacchinari.elimina_macchinario(m)):
                self.refresh()

    def manutenzione(self):
        m = self._selezionato()
        if m is not None and esegui(self, lambda: GestoreMacchinari.avvia_manutenzione(m)):
            self.refresh()

    def fine_manutenzione(self):
        m = self._selezionato()
        if m is not None and esegui(self, lambda: GestoreMacchinari.termina_manutenzione(m)):
            self.refresh()
