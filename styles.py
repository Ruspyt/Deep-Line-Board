import winreg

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

    if theme_name == "light":
        bg, panel, btn, btn_h, text, border, accent = "#EAECEF", "#DCE0E5", "#FFFFFF", "#F0F4F8", "#1E2229", "#BCC3CC", "#2B6CB0"
    elif theme_name == "custom":
        bg, panel, btn, btn_h, text, border, accent = custom_bg, custom_bg, "#3D3D3D", "#4F4F4F", "#FFFFFF", "#5A5A5A", "#E87D0D"
    else:  # Улучшенный тёмный стиль Blender
        bg, panel, btn, btn_h, text, border, accent = "#181818", "#262626", "#353535", "#454545", "#ECECEC", "#111111", "#E87D0D"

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
            background-color: {accent}; color: #FFFFFF; font-weight: bold; border: 1px solid #FF9E33;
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
