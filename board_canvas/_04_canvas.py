import copy, json
from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsPathItem,
    QGraphicsProxyWidget, QGraphicsPixmapItem
)
from PyQt6.QtMultimediaWidgets import QGraphicsVideoItem
from PyQt6.QtGui import QPainter, QPen, QColor
from PyQt6.QtCore import Qt
from lang import TEXTS
from shapes import build_shape_path, snap_axis_point
from text_dialog import ask_multiline_text
from flood_fill import compute_bucket_fill
from ._01_backgrounds import draw_board_background, get_surface_bg_color, snap_to_grid_if_needed
from ._02_easter_eggs import show_mona_lisa_popup
from ._03_renderer import render_scene_items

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
        self._interacting_with_item = False

    def _is_interactive_item(self, item):
        while item is not None:
            if isinstance(item, (QGraphicsProxyWidget, QGraphicsPixmapItem, QGraphicsVideoItem)):
                return True
            item = item.parentItem()
        return False

    def set_surface(self, surface: str):
        self.surface = surface
        self.viewport().update()

    def drawBackground(self, painter: QPainter, rect):
        draw_board_background(self.surface, painter, rect)

    def mousePressEvent(self, event):
        item = self.itemAt(event.pos())
        if self._is_interactive_item(item):
            self._interacting_with_item = True
            super().mousePressEvent(event)
            return

        self._interacting_with_item = False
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
        is_eraser = self.tool in ("rag", "sponge", "eraser")
        if self.shape_mode != "none" and not is_eraser:
            pos = snap_to_grid_if_needed(self.surface, pos)
        self.last_point = pos
        if self.shape_mode == "none" or is_eraser:
            c = get_surface_bg_color(self.surface) if is_eraser else self.pen_color
            w = self.tool_size * 3 if is_eraser else self.tool_size
            self.current_stroke = {"type": "stroke", "pts": [(pos.x(), pos.y())], "color": c.name(), "width": w}

    def mouseMoveEvent(self, event):
        if self._interacting_with_item:
            super().mouseMoveEvent(event)
            return
        if self.last_point is None:
            return
        pos = self.mapToScene(event.pos())
        is_eraser = self.tool in ("rag", "sponge", "eraser")
        if self.shape_mode != "none" and not is_eraser:
            pos = snap_to_grid_if_needed(self.surface, pos)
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
        if self._interacting_with_item:
            self._interacting_with_item = False
            super().mouseReleaseEvent(event)
            return
        if self.last_point and self.preview_item:
            pos = snap_to_grid_if_needed(self.surface, self.mapToScene(event.pos()))
            if self.shape_mode == "arrow":
                pos = snap_axis_point(self.last_point, pos)
            self.scene.removeItem(self.preview_item)
            self.preview_item = None
            is_mona = (self.undo_streak >= 10 and self.surface == "green_bg" and self.shape_mode == "arrow")
            self._push_action({"type": "shape", "shape": self.shape_mode, "x1": self.last_point.x(), "y1": self.last_point.y(), "x2": pos.x(), "y2": pos.y(), "color": self.pen_color.name(), "width": self.tool_size})
            if is_mona:
                self.undo_streak = 0
                show_mona_lisa_popup(self)
        elif self.current_stroke:
            self.strokes_data.append(self.current_stroke)
            self.redo_stack.clear()
            self.current_stroke = None
            self.undo_streak = 0
        self.last_point = None

    def _push_action(self, item: dict):
        self.strokes_data.append(item)
        self.redo_stack.clear()
        self.undo_streak = 0
        render_scene_items(self.scene, self.strokes_data)

    def undo(self):
        self.undo_streak += 1
        if self.strokes_data:
            self.redo_stack.append(self.strokes_data.pop())
            render_scene_items(self.scene, self.strokes_data)

    def redo(self):
        if self.redo_stack:
            self.strokes_data.append(self.redo_stack.pop())
            self.undo_streak = 0
            render_scene_items(self.scene, self.strokes_data)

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
        render_scene_items(self.scene, self.strokes_data)
