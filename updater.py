import webbrowser
import requests
from PyQt6.QtWidgets import QMessageBox
from lang import TEXTS

CURRENT_VERSION = "v1.0.0"
GITHUB_REPO = "Ruspyt/Deep-Line-Board"


def check_github_updates(parent, lang: str):
    t = TEXTS[lang]
    api_url = f"https://github.com{GITHUB_REPO}/releases/latest"
    try:
        resp = requests.get(api_url, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            latest = data.get("tag_name", CURRENT_VERSION)
            html_url = data.get("html_url", f"https://github.com{GITHUB_REPO}/releases")
            if latest != CURRENT_VERSION:
                ans = QMessageBox.question(parent, "GitHub Update", t["upd_new"].format(ver=latest))
                if ans == QMessageBox.StandardButton.Yes:
                    webbrowser.open(html_url)
            else:
                QMessageBox.information(parent, "GitHub Update", t["upd_ok"])
        else:
            QMessageBox.warning(parent, "GitHub Update", t["upd_err"])
    except Exception:
        QMessageBox.warning(parent, "GitHub Update", t["upd_err"])

if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    check_github_updates(None, "ru")
