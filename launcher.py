import os, sys, ctypes
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt
from main_window import MainWindow
from registry_cat import register_file_extensions
from updater import CURRENT_VERSION

def resource_path(rel_path: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel_path)

class DeeplineLauncher(QWidget):
    def __init__(self, open_file: str | None = None):
        super().__init__()
        self.open_file = open_file
        self.board_win = None
        self.setWindowTitle("Deepline Launcher")
        self.setWindowIcon(QIcon(resource_path("deepline_icon.ico")))
        self.setFixedSize(420, 260)
        self.setStyleSheet("""
            QWidget { background-color: #1A1A1A; color: #F0F0F0; font-family: 'Segoe UI'; }
            QLabel#Logo { font-size: 26px; font-weight: bold; color: #FFFFFF; }
            QLabel#Ver { font-size: 13px; color: #E87D0D; font-weight: bold; }
            QPushButton#StartBtn {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #F58E1D, stop:1 #C96500);
                color: #FFFFFF; font-size: 16px; font-weight: bold;
                border-radius: 8px; padding: 12px; border: 1px solid #FF9E33;
            }
            QPushButton#StartBtn:hover { background: #FF9524; }
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(14)

        title = QLabel("📐 Deepline Board", objectName="Logo")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        ver = QLabel(f"Версия: {CURRENT_VERSION}", objectName="Ver")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn = QPushButton("▶  Запустить", objectName="StartBtn")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedWidth(220)
        btn.clicked.connect(self.launch_board)

        layout.addWidget(title)
        layout.addWidget(ver)
        layout.addSpacing(10)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def launch_board(self):
        self.board_win = MainWindow()
        if self.open_file:
            self.board_win.canvas.load_from_file(self.open_file)
        self.board_win.show()
        self.close()

def main():
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("deepline.board.app.1.0")
    except Exception:
        pass
    register_file_extensions()
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(resource_path("deepline_icon.ico")))
    file_arg = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith((".doska", ".docet")) else None
    launcher = DeeplineLauncher(file_arg)
    launcher.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
