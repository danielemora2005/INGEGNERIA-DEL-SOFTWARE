"""Dati dimostrativi per provare l'applicazione (python main.py --demo)."""
from datetime import date, timedelta

from gestione import (GestoreUtenti, GestoreMagazzino, GestoreMacchinari, GestoreOrdini)


def carica_dati_demo():
    if GestoreUtenti.lista("segretaria") or GestoreMagazzino.materie_prime():
        return  # già popolato: non si duplica
    GestoreUtenti.crea_account("Giulia", "Bianchi", "segretaria@mes.it", "Segretaria1", "segretaria")
    GestoreUtenti.crea_account("Marco", "Rossi", "operatore@mes.it", "Operatore1", "operatore")
    acc = GestoreMagazzino.aggiungi_materia_prima("Acciaio C45", "kg", 500)
    alu = GestoreMagazzino.aggiungi_materia_prima("Barra alluminio", "m", 120)
    viti = GestoreMagazzino.aggiungi_materia_prima("Viti M8", "pz", 1000)
    olio = GestoreMagazzino.aggiungi_materia_prima("Olio lubrificante", "l", 12)
    for m, soglia in ((acc, 100), (alu, 50), (viti, 200), (olio, 10)):
        GestoreMagazzino.imposta_sottoscorta(m, soglia)
    albero = GestoreMagazzino.aggiungi_prodotto_finito("Albero di trasmissione", "Albero in acciaio C45 tornito")
    flangia = GestoreMagazzino.aggiungi_prodotto_finito("Flangia", "Flangia in alluminio con foratura")
    GestoreMagazzino.aggiungi_prodotto_finito("Staffa (senza distinta)")
    GestoreMagazzino.crea_distinta_base(albero, [(acc, 4.0), (olio, 0.2)])
    GestoreMagazzino.crea_distinta_base(flangia, [(alu, 1.5), (viti, 6)])
    GestoreMacchinari.aggiungi_macchinario("Tornio CNC 1", "Tornio")
    GestoreMacchinari.aggiungi_macchinario("Fresa 1", "Fresa")
    GestoreMacchinari.aggiungi_macchinario("Trapano a colonna", "Trapano")
    GestoreOrdini.crea_ordine(albero, 20, date.today() + timedelta(days=5))
    GestoreOrdini.crea_ordine(flangia, 30, date.today() + timedelta(days=10))
