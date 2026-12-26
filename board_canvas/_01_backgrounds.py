from PyQt6.QtGui import QPainter, QPen, QColor
from PyQt6.QtCore import QPointF

GRID_STEP = 35

def draw_board_background(surface: str, painter: QPainter, rect):
    if surface == "chalkboard":
        painter.fillRect(rect, QColor("#1E3F20"))
    elif surface == "green_bg":
        painter.fillRect(rect, QColor("#39FF14"))
    elif surface == "whiteboard":
        painter.fillRect(rect, QColor("#FFFFFF"))
    elif surface in ("grid", "lined"):
        painter.fillRect(rect, QColor("#FFFFFF"))
        painter.setPen(QPen(QColor("#7BAFD4"), 1.5))
        left = int(rect.left()) - (int(rect.left()) % GRID_STEP)
        top = int(rect.top()) - (int(rect.top()) % GRID_STEP)
        for y in range(top, int(rect.bottom()), GRID_STEP):
            painter.drawLine(int(rect.left()), y, int(rect.right()), y)
        if surface == "grid":
            for x in range(left, int(rect.right()), GRID_STEP):
                painter.drawLine(x, int(rect.top()), x, int(rect.bottom()))

def get_surface_bg_color(surface: str) -> QColor:
    if surface == "chalkboard":
        return QColor("#1E3F20")
    if surface == "green_bg":
        return QColor("#39FF14")
    return QColor("#FFFFFF")

def snap_to_grid_if_needed(surface: str, pos: QPointF) -> QPointF:
    if surface == "grid":
        sx = round(pos.x() / GRID_STEP) * GRID_STEP
        sy = round(pos.y() / GRID_STEP) * GRID_STEP
        return QPointF(sx, sy)
    return pos
