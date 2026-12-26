from PyQt6.QtWidgets import QGraphicsTextItem, QGraphicsPathItem, QGraphicsPixmapItem
from PyQt6.QtGui import QPen, QColor, QFont, QPainterPath
from PyQt6.QtCore import Qt, QPointF
from shapes import build_shape_path
from flood_fill import pixmap_from_b64

def _add_zero_label(scene, x1: float, y1: float, x2: float, y2: float, color: str):
    z = QGraphicsTextItem("0")
    z.setDefaultTextColor(QColor(color))
    z.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
    z.setPos(QPointF(x1 - 8, y1 + 10) if abs(x2 - x1) >= abs(y2 - y1) else QPointF(x1 - 28, y1 - 14))
    scene.addItem(z)

def render_scene_items(scene, strokes_data: list):
    scene.clear()
    for item in strokes_data:
        itype = item["type"]
        if itype == "stroke" and len(item["pts"]) > 1:
            path = QPainterPath(QPointF(*item["pts"][0]))
            for pt in item["pts"][1:]:
                path.lineTo(QPointF(*pt))
            p = QGraphicsPathItem(path)
            p.setPen(QPen(QColor(item["color"]), item["width"], Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            scene.addItem(p)
        elif itype == "shape":
            p = QGraphicsPathItem(build_shape_path(item["shape"], QPointF(item["x1"], item["y1"]), QPointF(item["x2"], item["y2"])))
            p.setPen(QPen(QColor(item["color"]), item["width"], Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            scene.addItem(p)
            if item["shape"] == "arrow":
                _add_zero_label(scene, item["x1"], item["y1"], item["x2"], item["y2"], item["color"])
        elif itype == "text":
            t = QGraphicsTextItem(item["text"])
            t.setDefaultTextColor(QColor(item["color"]))
            t.setFont(QFont("Consolas", item.get("size", 18)))
            t.setPos(QPointF(item["x"], item["y"]))
            scene.addItem(t)
        elif itype == "fill":
            pix_item = QGraphicsPixmapItem(pixmap_from_b64(item["b64"]))
            pix_item.setZValue(-1)
            scene.addItem(pix_item)
