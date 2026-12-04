"""Icone vettoriali disegnate con QPainter (nessun file immagine, nessun font di emoji).

Ogni icona è un semplice tracciato monocromatico 24x24 che viene colorato al volo:
grigio-azzurro quando la voce è inattiva, bianco quando è selezionata.
"""
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF


def _punti(*coppie):
    return QPolygonF([QPointF(x, y) for x, y in coppie])


def _disegna(nome, p):
    if nome == "home":
        p.drawPolyline(_punti((3, 12), (12, 4), (21, 12)))
        p.drawPolyline(_punti((6, 11), (6, 20), (18, 20), (18, 11)))
        p.drawLine(QPointF(10, 20), QPointF(10, 14))
        p.drawLine(QPointF(14, 20), QPointF(14, 14))
        p.drawLine(QPointF(10, 14), QPointF(14, 14))
    elif nome == "box":
        p.drawPolygon(_punti((12, 3), (20, 7.5), (20, 16.5), (12, 21), (4, 16.5), (4, 7.5)))
        p.drawPolyline(_punti((4, 7.5), (12, 12), (20, 7.5)))
        p.drawLine(QPointF(12, 12), QPointF(12, 21))
    elif nome == "list":
        for y in (7, 12, 17):
            p.drawLine(QPointF(9, y), QPointF(20, y))
            p.drawPoint(QPointF(4.5, y))
    elif nome == "orders":
        p.drawRoundedRect(QRectF(5, 4, 14, 17), 2, 2)
        p.drawRect(QRectF(9, 2, 6, 4))
        p.drawLine(QPointF(8, 11), QPointF(16, 11))
        p.drawLine(QPointF(8, 15), QPointF(14, 15))
    elif nome == "gear":
        p.drawEllipse(QPointF(12, 12), 3, 3)
        p.drawEllipse(QPointF(12, 12), 6.5, 6.5)
        for i in range(8):
            p.save()
            p.translate(12, 12)
            p.rotate(i * 45)
            p.drawLine(QPointF(0, -6.5), QPointF(0, -9.5))
            p.restore()
    elif nome == "bell":
        path = QPainterPath()
        path.moveTo(5, 17)
        path.lineTo(19, 17)
        path.lineTo(17.5, 15)
        path.lineTo(17.5, 10.5)
        path.cubicTo(17.5, 4.5, 6.5, 4.5, 6.5, 10.5)
        path.lineTo(6.5, 15)
        path.closeSubpath()
        p.drawPath(path)
        p.drawArc(QRectF(9.5, 17, 5, 4), 180 * 16, 180 * 16)
    elif nome == "users":
        p.drawEllipse(QPointF(9, 8), 3.2, 3.2)
        p.drawArc(QRectF(3, 13, 12, 11), 0, 180 * 16)
        p.drawEllipse(QPointF(17, 9), 2.6, 2.6)
        p.drawArc(QRectF(14, 14, 8, 8), 0, 180 * 16)
    elif nome == "chart":
        p.drawRect(QRectF(4, 13, 4, 7))
        p.drawRect(QRectF(10, 8, 4, 12))
        p.drawRect(QRectF(16, 4, 4, 16))
    elif nome == "save":
        p.drawRoundedRect(QRectF(4, 4, 16, 16), 2, 2)
        p.drawRect(QRectF(8, 4, 8, 5))
        p.drawRect(QRectF(7, 13, 10, 7))
    elif nome == "logout":
        p.drawPolyline(_punti((10, 4), (4, 4), (4, 20), (10, 20)))
        p.drawLine(QPointF(9, 12), QPointF(20, 12))
        p.drawPolyline(_punti((16, 8), (20, 12), (16, 16)))
    elif nome == "fabbrica":
        p.drawPolyline(_punti((3, 20), (3, 10), (9, 14), (9, 10), (15, 14), (15, 4), (18, 4), (18, 20), (3, 20)))


def pixmap(nome, colore, lato=24):
    scala = 2  # disegno al doppio della risoluzione per bordi più nitidi
    pm = QPixmap(lato * scala, lato * scala)
    pm.setDevicePixelRatio(scala)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(lato / 24, lato / 24)
    pen = QPen(QColor(colore), 1.8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    _disegna(nome, p)
    p.end()
    return pm


def icona_nav(nome, inattivo="#9fb0d0", attivo="#ffffff"):
    """QIcon con due stati: normale (inattiva) e 'On' (voce selezionata)."""
    ic = QIcon()
    ic.addPixmap(pixmap(nome, inattivo), QIcon.Mode.Normal, QIcon.State.Off)
    ic.addPixmap(pixmap(nome, attivo), QIcon.Mode.Normal, QIcon.State.On)
    return ic
