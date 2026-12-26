import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWebEngineWidgets import QWebEngineView
from main_window import MainWindow
from registry_cat import register_file_extensions

def main():
    register_file_extensions()
    app = QApplication(sys.argv)
    window = MainWindow()
    if len(sys.argv) > 1 and sys.argv[1].endswith((".doska", ".docet")):
        window.canvas.load_from_file(sys.argv[1])
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
