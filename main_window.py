import os, sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QComboBox, QLabel, QFrame, QColorDialog, QMessageBox, QFileDialog, QSlider
)
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt
from board_canvas import BoardCanvas
from styles import get_stylesheet
from registry_cat import check_and_show_cat
from media_tools import CameraOverlay, handle_media_insert
from updater import check_github_updates
from help_dialog import show_help_dialog
from lang import TEXTS

def resource_path(rel_path: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel_path)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang, self.theme, self.custom_color = "ru", "dark", "#282828"
        self.resize(1380, 780)
        self.setWindowIcon(QIcon(resource_path("deepline_icon.ico")))
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        self.top_bar = QFrame(objectName="TopBar")
        top_layout = QHBoxLayout(self.top_bar)
        main_layout.addWidget(self.top_bar)

        self.canvas = BoardCanvas()
        main_layout.addWidget(self.canvas)
        self.camera = CameraOverlay(self.canvas.scene)

        self.tool_panel = QFrame(objectName="ToolPanel")
        self.tool_layout = QHBoxLayout(self.tool_panel)
        main_layout.addWidget(self.tool_panel)

        self._init_controls(top_layout)
        self.apply_theme("dark")
        self.update_texts()
        self.sync_tools_with_surface()

    def _init_controls(self, top_layout):
        self.surf_lbl, self.surf_box = QLabel(), QComboBox()
        for k in ("chalkboard", "whiteboard", "grid", "lined", "green_bg"):
            self.surf_box.addItem("", k)
        self.surf_box.currentIndexChanged.connect(lambda: (self.canvas.set_surface(self.surf_box.currentData()), self.sync_tools_with_surface()))

        self.theme_lbl, self.theme_box = QLabel(), QComboBox()
        for k in ("dark", "light", "cyberpunk", "dracula", "nord", "forest", "newyear", "system", "custom"):
            self.theme_box.addItem("", k)
        self.theme_box.currentIndexChanged.connect(self.on_theme_changed)

        self.cam_btn = QPushButton()
        self.cam_btn.clicked.connect(lambda: self.camera.toggle(self, self.lang))
        self.media_btn = QPushButton()
        self.media_btn.clicked.connect(lambda: handle_media_insert(self, self.canvas.scene, self.lang, self.canvas.media_players))
        self.upd_btn = QPushButton()
        self.upd_btn.clicked.connect(lambda: check_github_updates(self, self.lang))
        self.lang_btn = QPushButton("RU/EN")
        self.lang_btn.clicked.connect(self.toggle_lang)
        self.save_btn = QPushButton()
        self.save_btn.clicked.connect(self.save_board)
        self.open_btn = QPushButton()
        self.open_btn.clicked.connect(self.open_board)
        self.help_btn = QPushButton("❓ F3")
        self.help_btn.setShortcut("F3")
        self.help_btn.clicked.connect(lambda: show_help_dialog(self, self.lang))
        self.pro_btn = QPushButton(objectName="ProBtn")
        self.pro_btn.clicked.connect(self.show_pro_joke)

        for w in (self.surf_lbl, self.surf_box, self.theme_lbl, self.theme_box, self.cam_btn,
                  self.media_btn, self.upd_btn, self.lang_btn, self.save_btn, self.open_btn, self.help_btn, self.pro_btn):
            top_layout.addWidget(w)

        self.undo_btn = QPushButton()
        self.undo_btn.setShortcut("Ctrl+Z")
        self.undo_btn.clicked.connect(self.canvas.undo)
        self.redo_btn = QPushButton()
        self.redo_btn.setShortcut("Ctrl+Y")
        self.redo_btn.clicked.connect(self.canvas.redo)
        self.tool_layout.addWidget(self.undo_btn)
        self.tool_layout.addWidget(self.redo_btn)

        self.tool_buttons = {}
        for tid in ("chalk", "marker", "pencil", "rag", "sponge", "eraser", "fill", "text"):
            btn = QPushButton()
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, t=tid: self.select_tool(t))
            self.tool_buttons[tid] = btn
            self.tool_layout.addWidget(btn)

        self.shape_lbl, self.shape_box = QLabel(), QComboBox()
        for sk in ("none", "line", "arrow", "rect", "circle", "tri", "rtri", "rhombus", "axes"):
            self.shape_box.addItem("", sk)
        self.shape_box.currentIndexChanged.connect(lambda: setattr(self.canvas, "shape_mode", self.shape_box.currentData()))

        self.size_lbl, self.size_slider = QLabel(), QSlider(Qt.Orientation.Horizontal)
        self.size_slider.setRange(1, 30); self.size_slider.setValue(5); self.size_slider.setFixedWidth(70)
        self.size_val = QLabel("5")
        self.size_slider.valueChanged.connect(lambda v: (setattr(self.canvas, "tool_size", v), self.size_val.setText(str(v))))

        self.color_btn = QPushButton()
        self.color_btn.clicked.connect(self.pick_color)
        self.clear_btn = QPushButton()
        self.clear_btn.clicked.connect(lambda: (self.canvas.clear_board(), check_and_show_cat(self, self.lang)))

        for w in (self.shape_lbl, self.shape_box, self.size_lbl, self.size_slider, self.size_val, self.color_btn, self.clear_btn):
            self.tool_layout.addWidget(w)

    def sync_tools_with_surface(self):
        s = self.canvas.surface
        rules = {"chalk": s == "chalkboard", "rag": s == "chalkboard", "marker": s == "whiteboard",
                 "sponge": s == "whiteboard", "pencil": s in ("grid", "lined", "green_bg"),
                 "eraser": s in ("grid", "lined", "green_bg"), "fill": True, "text": True}
        for tid, btn in self.tool_buttons.items():
            btn.setEnabled(rules[tid])
        self.select_tool("chalk" if s == "chalkboard" else ("marker" if s == "whiteboard" else "pencil"))

    def select_tool(self, tool_id: str):
        self.canvas.tool = tool_id
        for tid, btn in self.tool_buttons.items():
            btn.setChecked(tid == tool_id)

    def pick_color(self):
        c = QColorDialog.getColor(self.canvas.pen_color, self)
        if c.isValid():
            self.canvas.pen_color = c

    def on_theme_changed(self):
        t = self.theme_box.currentData()
        if t == "custom":
            c = QColorDialog.getColor()
            if c.isValid():
                self.custom_color = c.name()
        if t:
            self.apply_theme(t)

    def apply_theme(self, theme_name: str):
        self.theme = theme_name
        self.setStyleSheet(get_stylesheet(theme_name, self.custom_color))

    def toggle_lang(self):
        self.lang = "en" if self.lang == "ru" else "ru"
        self.canvas.lang = self.lang
        self.update_texts()

    def update_texts(self):
        t = TEXTS[self.lang]
        self.setWindowTitle(t["title"])
        for lbl, key in ((self.surf_lbl, "surfaces"), (self.theme_lbl, "theme"), (self.shape_lbl, "shapes"), (self.size_lbl, "size")):
            lbl.setText(t[key])
        for btn, key in ((self.undo_btn, "undo"), (self.redo_btn, "redo"), (self.cam_btn, "cam_btn"),
                         (self.media_btn, "media_btn"), (self.upd_btn, "upd_btn"), (self.save_btn, "save"),
                         (self.open_btn, "open"), (self.pro_btn, "pro"), (self.color_btn, "color"), (self.clear_btn, "clear_all")):
            btn.setText(t[key])
        for box in (self.surf_box, self.theme_box, self.shape_box):
            for i in range(box.count()):
                box.setItemText(i, t[box.itemData(i)])
        for tid, btn in self.tool_buttons.items():
            btn.setText(t[tid])

    def show_pro_joke(self):
        QMessageBox.critical(self, TEXTS[self.lang]["pro_title"], TEXTS[self.lang]["pro_msg"])

    def save_board(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save", "lesson.doska", "Doska (*.doska);;Docet (*.docet)")
        if path:
            self.canvas.save_to_file(path)

    def open_board(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open", "", "Board Files (*.doska *.docet)")
        if path:
            self.canvas.load_from_file(path)
