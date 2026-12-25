import sys
import winreg
from PyQt6.QtWidgets import QMessageBox, QWidget
from lang import TEXTS

REG_PATH = r"Software\deepline\katpaxel.droow32"
VALUE_NAME = "ClearCount"

def register_file_extensions():
    exe_cmd = f'"{sys.executable}" "{sys.argv[0]}" "%1"' if not getattr(sys, "frozen", False) else f'"{sys.executable}" "%1"'
    for ext in (".doska", ".docet"):
        try:
            k1 = winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{ext}")
            winreg.SetValue(k1, "", winreg.REG_SZ, "DeeplineBoard.Document")
            winreg.CloseKey(k1)
        except Exception:
            pass
    try:
        k2 = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\DeeplineBoard.Document\shell\open\command")
        winreg.SetValue(k2, "", winreg.REG_SZ, exe_cmd)
        winreg.CloseKey(k2)
    except Exception:
        pass

def increment_clear_counter() -> int:
    count = 0
    try:
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_PATH)
        try:
            current_val, _ = winreg.QueryValueEx(key, VALUE_NAME)
            count = int(current_val)
        except FileNotFoundError:
            count = 0
        count += 1
        winreg.SetValueEx(key, VALUE_NAME, 0, winreg.REG_DWORD, count)
        winreg.CloseKey(key)
    except Exception:
        pass
    return count

def check_and_show_cat(parent: QWidget, lang: str):
    count = increment_clear_counter()
    if count > 0 and count % 100 == 0:
        t = TEXTS[lang]
        msg = QMessageBox(parent)
        msg.setWindowTitle(t["cat_title"])
        msg.setText(t["cat_msg"].format(count=count))
        msg.setStyleSheet("QLabel { font-size: 15px; font-weight: bold; }")
        msg.exec()
