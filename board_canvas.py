import os, copy, json
from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsTextItem, QGraphicsPathItem,
    QGraphicsPixmapItem, QDialog, QVBoxLayout, QLabel
)
from PyQt6.QtGui import QPainter, QPen, QColor, QFont, QPainterPath, QPixmap
from PyQt6.QtCore import Qt, QPointF
from lang import TEXTS
from shapes import build_shape_path, snap_axis_point
from text_dialog import ask_multiline_text
from flood_fill import compute_bucket_fill, pixmap_from_b64

class BoardCanvas(QGraphicsView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.scene.setSceneRect(0, 0, 1600, 900)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)

        self.surface, self.tool, self.shape_mode, self.lang = "chalkboard", "chalk", "none", "ru"
        self.tool_size, self.pen_color = 5, QColor("#FFFFFF")
        self.last_point, self.preview_item, self.current_stroke = None, None, None
        self.strokes_data, self.redo_stack, self.media_players = [], [], []
        self.undo_streak = 0

    def set_surface(self, surface: str):
        self.surface = surface
        self.viewport().update()

    def drawBackground(self, painter: QPainter, rect):
        if self.surface == "chalkboard":
            painter.fillRect(rect, QColor("#1E3F20"))
        elif self.surface == "green_bg":
            painter.fillRect(rect, QColor("#39FF14"))
        elif self.surface == "whiteboard":
            painter.fillRect(rect, QColor("#FFFFFF"))
        elif self.surface in ("grid", "lined"):
            painter.fillRect(rect, QColor("#FFFFFF"))
            painter.setPen(QPen(QColor("#7BAFD4"), 1.5))
            step = 35
            left, top = int(rect.left()) - (int(rect.left()) % step), int(rect.top()) - (int(rect.top()) % step)
            for y in range(top, int(rect.bottom()), step):
                painter.drawLine(int(rect.left()), y, int(rect.right()), y)
            if self.surface == "grid":
                for x in range(left, int(rect.right()), step):
                    painter.drawLine(x, int(rect.top()), x, int(rect.bottom()))

    def get_bg_color(self) -> QColor:
        if self.surface == "chalkboard":
            return QColor("#1E3F20")
        if self.surface == "green_bg":
            return QColor("#39FF14")
        return QColor("#FFFFFF")

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return
        pos = self.mapToScene(event.pos())
        if self.tool == "fill":
            b64 = compute_bucket_fill(self.scene, int(pos.x()), int(pos.y()), self.pen_color)
            if b64:
                self._push_action({"type": "fill", "b64": b64})
            return
        if self.tool == "text":
            text, ok = ask_multiline_text(self, TEXTS[self.lang]["text_hint"])
            if ok and text:
                self._push_action({"type": "text", "text": text, "x": pos.x(), "y": pos.y(), "color": self.pen_color.name(), "size": max(14, self.tool_size * 2)})
            return
        self.last_point = pos
        if self.shape_mode == "none" or self.tool in ("rag", "sponge", "eraser"):
            is_eraser = self.tool in ("rag", "sponge", "eraser")
            c = self.get_bg_color() if is_eraser else self.pen_color
            w = self.tool_size * 3 if is_eraser else self.tool_size
            self.current_stroke = {"type": "stroke", "pts": [(pos.x(), pos.y())], "color": c.name(), "width": w}

    def mouseMoveEvent(self, event):
        if self.last_point is None:
            return
        pos = self.mapToScene(event.pos())
        is_eraser = self.tool in ("rag", "sponge", "eraser")
        if self.shape_mode != "none" and not is_eraser:
            if self.preview_item:
                self.scene.removeItem(self.preview_item)
            self.preview_item = QGraphicsPathItem(build_shape_path(self.shape_mode, self.last_point, pos))
            self.preview_item.setPen(QPen(self.pen_color, self.tool_size, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            self.scene.addItem(self.preview_item)
        elif self.current_stroke:
            pen = QPen(QColor(self.current_stroke["color"]), self.current_stroke["width"], Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            self.scene.addLine(self.last_point.x(), self.last_point.y(), pos.x(), pos.y(), pen)
            self.current_stroke["pts"].append((pos.x(), pos.y()))
            self.last_point = pos

    def mouseReleaseEvent(self, event):
        if self.last_point and self.preview_item:
            pos = self.mapToScene(event.pos())
            if self.shape_mode == "arrow":
                pos = snap_axis_point(self.last_point, pos)
            self.scene.removeItem(self.preview_item)
            self.preview_item = None
            is_mona = (self.undo_streak >= 10 and self.surface == "green_bg" and self.shape_mode == "arrow")
            self._push_action({"type": "shape", "shape": self.shape_mode, "x1": self.last_point.x(), "y1": self.last_point.y(), "x2": pos.x(), "y2": pos.y(), "color": self.pen_color.name(), "width": self.tool_size})
            if is_mona:
                self._show_mona_lisa()
        elif self.current_stroke:
            self.strokes_data.append(self.current_stroke)
            self.redo_stack.clear()
            self.current_stroke = None
            self.undo_streak = 0
        self.last_point = None

    def _show_mona_lisa(self):
        self.undo_streak = 0
        dlg = QDialog(self)
        dlg.setWindowTitle("🖼️ Мона Лиза (Пасхалка!)")
        layout = QVBoxLayout(dlg)
        lbl = QLabel()
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for name in ("mona_lisa.png", "mona_lisa.jpg", "mona.png", "mona.jpg"):
            if os.path.exists(name):
                lbl.setPixmap(QPixmap(name).scaled(900, 750, Qt.AspectRatioMode.KeepAspectRatio))
                break
        else:
            lbl.setText("🖼️\n( ˘ ‿ ˘ )\n[ Мона Лиза ]\n\nПоложите файл mona_lisa.png в папку с программой!")
            lbl.setStyleSheet("font-size: 34px; font-weight: bold; color: #E87D0D; background: #1A1A1A; padding: 40px;")
        layout.addWidget(lbl)
        dlg.showFullScreen()
        dlg.exec()

    def _push_action(self, item: dict):
        self.strokes_data.append(item)
        self.redo_stack.clear()
        self.undo_streak = 0
        self._redraw_all()

    def undo(self):
        if self.strokes_data:
            self.redo_stack.append(self.strokes_data.pop())
            self.undo_streak += 1
            self._redraw_all()

    def redo(self):
        if self.redo_stack:
            self.strokes_data.append(self.redo_stack.pop())
            self.undo_streak = 0
            self._redraw_all()

    def _add_zero_label(self, x1: float, y1: float, x2: float, y2: float, color: str):
        z = QGraphicsTextItem("0")
        z.setDefaultTextColor(QColor(color))
        z.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        z.setPos(QPointF(x1 - 8, y1 + 10) if abs(x2 - x1) >= abs(y2 - y1) else QPointF(x1 - 28, y1 - 14))
        self.scene.addItem(z)

    def _redraw_all(self):
        self.scene.clear()
        for item in self.strokes_data:
            if item["type"] == "stroke" and len(item["pts"]) > 1:
                path = QPainterPath(QPointF(*item["pts"][0]))
                for pt in item["pts"][1:]:
                    path.lineTo(QPointF(*pt))
                p = QGraphicsPathItem(path)
                p.setPen(QPen(QColor(item["color"]), item["width"], Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
                self.scene.addItem(p)
            elif item["type"] == "shape":
                p = QGraphicsPathItem(build_shape_path(item["shape"], QPointF(item["x1"], item["y1"]), QPointF(item["x2"], item["y2"])))
                p.setPen(QPen(QColor(item["color"]), item["width"], Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                self.scene.addItem(p)
                if item["shape"] == "arrow":
                    self._add_zero_label(item["x1"], item["y1"], item["x2"], item["y2"], item["color"])
            elif item["type"] == "text":
                t = QGraphicsTextItem(item["text"])
                t.setDefaultTextColor(QColor(item["color"]))
                t.setFont(QFont("Consolas", item.get("size", 18)))
                t.setPos(QPointF(item["x"], item["y"]))
                self.scene.addItem(t)
            elif item["type"] == "fill":
                pix_item = QGraphicsPixmapItem(pixmap_from_b64(item["b64"]))
                pix_item.setZValue(-1)
                self.scene.addItem(pix_item)

    def clear_board(self):
        self.scene.clear()
        self.strokes_data.clear()
        self.redo_stack.clear()
        self.undo_streak = 0

    def save_to_file(self, filepath: str):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump({"surface": self.surface, "items": self.strokes_data}, f, ensure_ascii=False)

    def load_from_file(self, filepath: str):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.set_surface(data.get("surface", "chalkboard"))
        self.strokes_data = copy.deepcopy(data.get("items", []))
        self.redo_stack.clear()
        self._redraw_all()
