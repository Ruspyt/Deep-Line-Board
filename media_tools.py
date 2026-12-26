import requests
import cv2
from PyQt6.QtWidgets import (
    QGraphicsPixmapItem, QGraphicsItem, QFileDialog, QGraphicsProxyWidget,
    QInputDialog, QMessageBox, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
)
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import QTimer, QUrl, Qt
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QGraphicsVideoItem
from PyQt6.QtWebEngineWidgets import QWebEngineView
from lang import TEXTS

class CameraOverlay:
    def __init__(self, scene):
        self.scene = scene
        self.cap = None
        self.item = None
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)

    def toggle(self, parent=None, lang="ru"):
        if self.cap is not None:
            self.timer.stop()
            self.cap.release()
            self.cap = None
            if self.item:
                self.scene.removeItem(self.item)
                self.item = None
            return
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.cap = None
            if parent:
                QMessageBox.warning(parent, "Camera", TEXTS[lang]["cam_err"])
            return
        self.item = QGraphicsPixmapItem()
        self.item.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.item.setZValue(5)
        self.item.setPos(20, 20)
        self.scene.addItem(self.item)
        self.timer.start(33)

    def _update_frame(self):
        if self.cap and self.item:
            ok, frame = self.cap.read()
            if ok:
                frame = cv2.resize(frame, (320, 240))
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb.shape
                img = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888).copy()
                self.item.setPixmap(QPixmap.fromImage(img))

class MovableWebProxy(QGraphicsProxyWidget):
    def __init__(self, header_height=36, close_btn=None):
        super().__init__()
        self._header_height = header_height
        self._close_btn = close_btn
        self._drag_offset = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and event.pos().y() <= self._header_height:
            if self._close_btn and self._close_btn.geometry().contains(event.pos().toPoint()):
                super().mousePressEvent(event)
                return
            self._drag_offset = event.scenePos() - self.pos()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None:
            self.setPos(event.scenePos() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._drag_offset is not None:
            self._drag_offset = None
            event.accept()
            return
        super().mouseReleaseEvent(event)

def add_web_widget_to_board(scene, url: str):
    container = QWidget()
    container.resize(760, 500)
    layout = QVBoxLayout(container)
    layout.setContentsMargins(4, 4, 4, 4)
    layout.setSpacing(4)

    bar = QHBoxLayout()
    lbl = QLabel(f"🌐 {url[:50]} (потяни за панель)")
    close_btn = QPushButton("✖")
    close_btn.setFixedWidth(28)
    bar.addWidget(lbl)
    bar.addStretch()
    bar.addWidget(close_btn)
    layout.addLayout(bar)

    view = QWebEngineView()
    view.setUrl(QUrl(url))
    layout.addWidget(view)

    proxy = MovableWebProxy(header_height=36, close_btn=close_btn)
    proxy.setWidget(container)
    proxy.setFlags(
        QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
        | QGraphicsItem.GraphicsItemFlag.ItemIsFocusable
    )
    proxy.setPos(80, 60)
    proxy.setZValue(4)
    scene.addItem(proxy)

    def close_browser():
        view.setUrl(QUrl("about:blank"))
        scene.removeItem(proxy)
        container.deleteLater()

    close_btn.clicked.connect(close_browser)

def handle_media_insert(parent, scene, lang: str, players_list: list):
    url, ok = QInputDialog.getText(parent, "Media", TEXTS[lang]["url_prompt"])
    if not ok:
        return
    url = url.strip()
    if url:
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        try:
            r = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
            ctype = r.headers.get("Content-Type", "").lower()
            if "image" in ctype or url.lower().split("?")[0].endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp")):
                pix = QPixmap()
                if pix.loadFromData(r.content):
                    item = QGraphicsPixmapItem(pix.scaledToWidth(380))
                    item.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
                    scene.addItem(item)
                    return
        except Exception:
            pass
        add_web_widget_to_board(scene, url)
        return

    path, _ = QFileDialog.getOpenFileName(parent, "File", "", "Media (*.png *.jpg *.jpeg *.gif *.mp4 *.avi *.mp3 *.wav)")
    if not path:
        return
    if path.lower().endswith((".png", ".jpg", ".jpeg", ".gif")):
        item = QGraphicsPixmapItem(QPixmap(path).scaledToWidth(380))
        item.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        scene.addItem(item)
    else:
        player = QMediaPlayer()
        audio = QAudioOutput()
        player.setAudioOutput(audio)
        player.setSource(QUrl.fromLocalFile(path))
        if path.lower().endswith((".mp4", ".avi")):
            v_item = QGraphicsVideoItem()
            v_item.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
            scene.addItem(v_item)
            player.setVideoOutput(v_item)
        player.play()
        players_list.append((player, audio))
