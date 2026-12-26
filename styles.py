import winreg

THEMES = {
    "dark":      ("#181818", "#262626", "#353535", "#454545", "#ECECEC", "#111111", "#E87D0D"),
    "light":     ("#EAECEF", "#DCE0E5", "#FFFFFF", "#F0F4F8", "#1E2229", "#BCC3CC", "#2B6CB0"),
    "cyberpunk": ("#0D0221", "#19053A", "#260859", "#380D82", "#00F0FF", "#FF007F", "#FF007F"),
    "dracula":   ("#282A36", "#343746", "#44475A", "#565A73", "#F8F8F2", "#1E1F29", "#BD93F9"),
    "nord":      ("#2E3440", "#3B4252", "#434C5E", "#4C566A", "#ECEFF4", "#242933", "#88C0D0"),
    "forest":    ("#0F1F17", "#183024", "#214232", "#2C5742", "#E2F1E8", "#0A140F", "#39FF14"),
    "newyear":   ("#0B192C", "#13294B", "#1E3E62", "#2B5482", "#FFF8E7", "#D4AF37", "#E63946"),
}

def is_windows_light_theme() -> bool:
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return val == 1
    except Exception:
        return False

def get_stylesheet(theme_name: str, custom_bg: str = "#282828") -> str:
    if theme_name == "system":
        theme_name = "light" if is_windows_light_theme() else "dark"

    if theme_name == "custom":
        bg, panel, btn, btn_h, text, border, accent = custom_bg, custom_bg, "#3D3D3D", "#4F4F4F", "#FFFFFF", "#5A5A5A", "#E87D0D"
    else:
        bg, panel, btn, btn_h, text, border, accent = THEMES.get(theme_name, THEMES["dark"])

    return f"""
        QMainWindow, QWidget {{ background-color: {bg}; color: {text}; font-family: 'Segoe UI', sans-serif; font-size: 13px; }}
        QFrame#TopBar, QFrame#ToolPanel {{
            background-color: {panel}; border: 1px solid {border}; border-radius: 8px; padding: 2px;
        }}
        QPushButton {{
            background-color: {btn}; border: 1px solid {border}; border-radius: 5px;
            padding: 6px 11px; color: {text}; font-weight: 500;
        }}
        QPushButton:hover {{ background-color: {btn_h}; border: 1px solid {accent}; }}
        QPushButton:disabled {{ color: #6E6E6E; background-color: {panel}; }}
        QPushButton:checked {{
            background-color: {accent}; color: #FFFFFF; font-weight: bold; border: 1px solid #FFFFFF;
        }}
        QPushButton#ProBtn {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #F59E0B, stop:1 #B45309);
            color: #FFFFFF; font-weight: bold; border: 1px solid #FBBF24;
        }}
        QComboBox {{
            background-color: {btn}; border: 1px solid {border}; border-radius: 5px; padding: 5px 9px; color: {text};
        }}
        QComboBox:hover {{ border: 1px solid {accent}; }}
        QSlider::groove:horizontal {{ height: 6px; background: {border}; border-radius: 3px; }}
        QSlider::handle:horizontal {{ background: {accent}; width: 14px; margin: -4px 0; border-radius: 7px; }}
    """
