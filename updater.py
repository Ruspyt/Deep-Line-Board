import os, sys, time, winreg, zipfile, webbrowser, subprocess
import requests
from PyQt6.QtWidgets import QMessageBox, QApplication
from lang import TEXTS

CURRENT_VERSION = "v1.0.1"
OWNER, REPO = "Ruspyt", "Deep-Line-Board"
REG_PATH = r"Software\deepline\katpaxel.droow32"

def _parse_ver(v: str) -> tuple[int, ...]:
    nums = [int(x) for x in v.lstrip("vV").split(".") if x.isdigit()]
    return tuple(nums) if nums else (0, 0, 0)

def _is_snoozed() -> bool:
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH)
        until, _ = winreg.QueryValueEx(key, "RemindUntil")
        winreg.CloseKey(key)
        return time.time() < float(until)
    except Exception:
        return False

def _snooze_5_days():
    try:
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_PATH)
        winreg.SetValueEx(key, "RemindUntil", 0, winreg.REG_SZ, str(time.time() + 5 * 86400))
        winreg.CloseKey(key)
    except Exception:
        pass

def _download_and_extract(parent, zip_url: str, ver: str, html_url: str):
    try:
        r = requests.get(zip_url, timeout=25, headers={"User-Agent": "Deep-Line-Board-Updater"})
        r.raise_for_status()
        base_dir = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
        upd_dir = os.path.join(base_dir, f"Update_{ver}")
        os.makedirs(upd_dir, exist_ok=True)
        zip_path = os.path.join(upd_dir, f"DeepLineBoard_{ver}.zip")
        with open(zip_path, "wb") as f:
            f.write(r.content)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(upd_dir)
        QMessageBox.information(parent, "GitHub Update", f"Обновление {ver} скачано и распаковано в:\n{upd_dir}")
        subprocess.Popen(["explorer", upd_dir])
    except Exception:
        webbrowser.open(html_url)

def _ask_install_dialog(parent, new_ver: str) -> str:
    box = QMessageBox(parent)
    box.setWindowTitle("Обновление Deep-Line Board")
    box.setIcon(QMessageBox.Icon.Question)
    box.setText(f"Вы хотите установить {new_ver} ?")
    btn_yes = box.addButton("Да", QMessageBox.ButtonRole.YesRole)
    btn_later = box.addButton("Напомнить через 5 дней", QMessageBox.ButtonRole.ActionRole)
    box.addButton("Нет", QMessageBox.ButtonRole.NoRole)
    box.exec()
    if box.clickedButton() == btn_yes:
        return "yes"
    if box.clickedButton() == btn_later:
        return "later"
    return "no"

def check_github_updates(parent, lang: str = "ru", silent_if_snoozed: bool = False):
    if silent_if_snoozed and _is_snoozed():
        return
    t = TEXTS[lang]
    api_url = "/".join(["https://github.com", "repos", OWNER, REPO, "releases", "latest"])
    web_url = "/".join(["https://github.com", OWNER, REPO, "releases", "latest"])
    headers = {"User-Agent": "Deep-Line-Board-Updater"}
    try:
        resp = requests.get(api_url, timeout=8, headers=headers)
        zip_url, html_url, latest = None, web_url, CURRENT_VERSION
        if resp.status_code == 200 and "application/json" in resp.headers.get("Content-Type", ""):
            data = resp.json()
            latest = data.get("tag_name", CURRENT_VERSION)
            html_url = data.get("html_url", web_url)
            for asset in data.get("assets", []):
                if asset.get("name", "").lower().endswith(".zip"):
                    zip_url = asset.get("browser_download_url")
                    break
        else:
            web_resp = requests.get(web_url, timeout=8, headers=headers)
            latest = web_resp.url.rstrip("/").split("/")[-1]
            html_url = web_resp.url

        if _parse_ver(latest) > _parse_ver(CURRENT_VERSION):
            choice = _ask_install_dialog(parent, latest)
            if choice == "yes":
                _download_and_extract(parent, zip_url, latest, html_url) if zip_url else webbrowser.open(html_url)
            elif choice == "later":
                _snooze_5_days()
        elif not silent_if_snoozed:
            QMessageBox.information(parent, "GitHub Update", t["upd_ok"])
    except Exception as e:
        if not silent_if_snoozed:
            QMessageBox.warning(parent, "GitHub Update", f"{t['upd_err']}\n{e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    check_github_updates(None, "ru")

