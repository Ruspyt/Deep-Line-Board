from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton
from PyQt6.QtCore import Qt

class FractionTextEdit(QTextEdit):
    def __init__(self, dialog):
        super().__init__()
        self.dialog = dialog

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                super().keyPressEvent(event)  # Новая строка по Shift+Enter
            else:
                self.dialog.accept()  # Готово по Enter
        else:
            super().keyPressEvent(event)

def ask_multiline_text(parent, hint: str) -> tuple[str, bool]:
    dlg = QDialog(parent)
    dlg.setWindowTitle("Text / Дроби")
    dlg.resize(360, 180)
    layout = QVBoxLayout(dlg)
    layout.addWidget(QLabel(hint))
    editor = FractionTextEdit(dlg)
    editor.setPlaceholderText("Например:\n  3\n-----\n  4")
    layout.addWidget(editor)
    btn = QPushButton("OK")
    btn.clicked.connect(dlg.accept)
    layout.addWidget(btn)
    ok = dlg.exec() == QDialog.DialogCode.Accepted
    return editor.toPlainText(), ok
