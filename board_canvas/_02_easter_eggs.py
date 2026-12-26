from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel
from PyQt6.QtSvgWidgets import QSvgWidget
from PyQt6.QtCore import Qt, QByteArray

MONA_LISA_SVG = """<svg xmlns="http://w3.org" viewBox="0 0 400 520">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#3b5e4d"/><stop offset="100%" stop-color="#8ba67e"/>
    </linearGradient>
    <linearGradient id="skin" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f2cfa5"/><stop offset="100%" stop-color="#cfa06b"/>
    </linearGradient>
  </defs>
  <rect width="400" height="520" rx="18" fill="#4a2e14" stroke="#d4af37" stroke-width="14"/>
  <rect x="24" y="24" width="352" height="472" fill="url(#sky)"/>
  <path d="M24 310 Q110 250 200 295 T376 280 L376 496 L24 496 Z" fill="#2d4736"/>
  <path d="M24 350 Q140 320 230 360 T376 340 L376 496 L24 496 Z" fill="#1e3326"/>
  <path d="M90 496 C95 365 135 320 200 320 C265 320 305 365 310 496 Z" fill="#231c18"/>
  <path d="M135 325 Q200 375 265 325 L250 385 Q200 410 150 385 Z" fill="url(#skin)"/>
  <path d="M120 230 C115 115 285 115 280 230 C285 310 295 360 275 390 L125 390 C105 360 115 310 120 230 Z" fill="#1a110b"/>
  <ellipse cx="200" cy="225" rx="58" ry="74" fill="url(#skin)"/>
  <path d="M142 200 Q165 135 200 135 Q235 135 258 200 Q235 162 200 162 Q165 162 142 200 Z" fill="#1a110b"/>
  <path d="M164 205 Q176 198 188 204 M212 204 Q224 198 236 205" stroke="#4a3219" stroke-width="2.5" fill="none"/>
  <ellipse cx="176" cy="214" rx="8" ry="5" fill="#fff"/><circle cx="175" cy="214" r="3.5" fill="#2b1b0e"/>
  <ellipse cx="224" cy="214" rx="8" ry="5" fill="#fff"/><circle cx="223" cy="214" r="3.5" fill="#2b1b0e"/>
  <path d="M200 214 L195 244 L205 246" stroke="#b88652" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  <path d="M182 264 Q200 273 218 263" stroke="#8c4a3c" stroke-width="3" fill="none" stroke-linecap="round"/>
  <ellipse cx="205" cy="435" rx="68" ry="26" fill="url(#skin)" transform="rotate(-8 205 435)"/>
  <ellipse cx="195" cy="450" rx="64" ry="24" fill="#e0b584" transform="rotate(6 195 450)"/>
</svg>"""

def show_mona_lisa_popup(parent):
    dlg = QDialog(parent)
    dlg.setWindowTitle("🖼️ Мона Лиза (Пасхалка! Нажмите Esc для выхода)")
    dlg.setStyleSheet("background-color: #121212; color: #E87D0D;")
    layout = QVBoxLayout(dlg)
    layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

    svg_widget = QSvgWidget()
    svg_widget.load(QByteArray(MONA_LISA_SVG.encode("utf-8")))
    svg_widget.setFixedSize(520, 680)

    hint = QLabel("🖼️ Секретная Мона Лиза! Нажмите Esc, чтобы вернуться к доске")
    hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
    hint.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 10px;")

    layout.addWidget(svg_widget, alignment=Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(hint)
    dlg.showFullScreen()
    dlg.exec()
