import base64
import cv2
import numpy as np
from PyQt6.QtGui import QImage, QPixmap, QPainter, QColor
from PyQt6.QtCore import QRectF, QByteArray, QBuffer, QIODevice

def compute_bucket_fill(scene, x: int, y: int, fill_color: QColor) -> str | None:
    w, h = 1600, 900
    if not (0 <= x < w and 0 <= y < h):
        return None

    img = QImage(w, h, QImage.Format.Format_RGBA8888)
    img.fill(0)
    painter = QPainter(img)
    scene.render(painter, QRectF(0, 0, w, h), QRectF(0, 0, w, h))
    painter.end()

    ptr = img.bits()
    ptr.setsize(h * w * 4)
    arr = np.frombuffer(ptr, np.uint8).reshape((h, w, 4))

    barrier = (arr[:, :, 3] > 20).astype(np.uint8) * 255
    if barrier[y, x] > 0:
        return None

    mask = np.zeros((h + 2, w + 2), np.uint8)
    mask[1:-1, 1:-1] = barrier

    canvas = np.zeros((h, w, 3), np.uint8)
    cv2.floodFill(canvas, mask, (x, y), (255, 255, 255), flags=cv2.FLOODFILL_MASK_ONLY | (255 << 8))

    filled_area = (mask[1:-1, 1:-1] == 255) & (barrier == 0)
    result = np.zeros((h, w, 4), np.uint8)
    result[filled_area] = [fill_color.red(), fill_color.green(), fill_color.blue(), 255]

    out_img = QImage(result.data, w, h, w * 4, QImage.Format.Format_RGBA8888).copy()
    ba = QByteArray()
    buf = QBuffer(ba)
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    out_img.save(buf, "PNG")
    return base64.b64encode(bytes(ba)).decode("ascii")

def pixmap_from_b64(b64_str: str) -> QPixmap:
    pix = QPixmap()
    pix.loadFromData(base64.b64decode(b64_str), "PNG")
    return pix
