import math
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QPolygonF, QPainterPath

def snap_axis_point(p1: QPointF, p2: QPointF) -> QPointF:
    if abs(p2.x() - p1.x()) >= abs(p2.y() - p1.y()):
        return QPointF(p2.x(), p1.y())  # Строго горизонтально
    return QPointF(p1.x(), p2.y())      # Строго вертикально

def build_shape_path(shape: str, p1: QPointF, p2: QPointF) -> QPainterPath:
    path = QPainterPath()
    if shape == "arrow":
        p2 = snap_axis_point(p1, p2)

    x1, y1, x2, y2 = p1.x(), p1.y(), p2.x(), p2.y()
    rect = QRectF(p1, p2).normalized()

    if shape == "line":
        path.moveTo(p1)
        path.lineTo(p2)
    elif shape == "arrow":
        path.moveTo(p1)
        path.lineTo(p2)
        angle = math.atan2(y2 - y1, x2 - x1)
        nx, ny = -math.sin(angle), math.cos(angle)
        path.moveTo(x1 - nx * 12, y1 - ny * 12)
        path.lineTo(x1 + nx * 12, y1 + ny * 12)
        size = 16
        a1 = QPointF(x2 - size * math.cos(angle - 0.4), y2 - size * math.sin(angle - 0.4))
        a2 = QPointF(x2 - size * math.cos(angle + 0.4), y2 - size * math.sin(angle + 0.4))
        path.moveTo(p2); path.lineTo(a1)
        path.moveTo(p2); path.lineTo(a2)
    elif shape == "rect":
        path.addRect(rect)
    elif shape == "circle":
        path.addEllipse(rect)
    elif shape == "tri":
        poly = QPolygonF([QPointF((x1 + x2) / 2, y1), QPointF(x1, y2), QPointF(x2, y2)])
        path.addPolygon(poly)
        path.closeSubpath()
    elif shape == "rtri":
        poly = QPolygonF([QPointF(x1, y1), QPointF(x1, y2), QPointF(x2, y2)])
        path.addPolygon(poly)
        path.closeSubpath()
    elif shape == "rhombus":
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        poly = QPolygonF([QPointF(cx, y1), QPointF(x2, cy), QPointF(cx, y2), QPointF(x1, cy)])
        path.addPolygon(poly)
        path.closeSubpath()
    elif shape == "axes":
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        path.moveTo(rect.left(), cy); path.lineTo(rect.right(), cy)
        path.moveTo(cx, rect.bottom()); path.lineTo(cx, rect.top())
        path.moveTo(rect.right(), cy); path.lineTo(rect.right() - 10, cy - 6)
        path.moveTo(rect.right(), cy); path.lineTo(rect.right() - 10, cy + 6)
        path.moveTo(cx, rect.top()); path.lineTo(cx - 6, rect.top() + 10)
        path.moveTo(cx, rect.top()); path.lineTo(cx + 6, rect.top() + 10)
    return path
