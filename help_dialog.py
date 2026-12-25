from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextBrowser, QPushButton

HELP_HTML = {
    "ru": """
    <h2 style="color:#E87D0D;">📐 Инструкция — Deepline Board</h2>
    <p><b>1. Поверхности и инструменты:</b></p>
    <ul>
        <li><b>Школьная доска:</b> работают <i>Мел</i> и <i>Тряпка</i>.</li>
        <li><b>Глянцевая белая:</b> работают <i>Маркер</i> и <i>Губка</i>.</li>
        <li><b>Клеточка / Линейка / Зелёный фон:</b> работают <i>Мульти-карандаш</i> и <i>Ластик</i>.</li>
        <li><b>Ведро:</b> заливает замкнутую фигуру или всю пустую доску выбранным цветом.</li>
    </ul>
    <p><b>2. Математика и текст:</b></p>
    <ul>
        <li><b>Фигуры:</b> Отрезок, Вектор, Прямоугольник, Круг, Треугольники, Ромб и Оси X/Y.</li>
        <li><b>Текст и дроби:</b> нажмите <b>Shift + Enter</b> для переноса строки (удобно писать числитель и знаменатель), <b>Enter</b> — готово.</li>
    </ul>
    <p><b>3. Горячие клавиши и медиа:</b></p>
    <ul>
        <li><b>Ctrl + Z / Ctrl + Y:</b> отменить или вернуть действие на один шаг.</li>
        <li><b>F3:</b> открыть эту инструкцию.</li>
        <li><b>Камера / Файл / Ссылка:</b> выводит веб-камеру в угол доски, вставляет картинки или открывает сайт прямо поверх доски.</li>
        <li><b>Сохранение:</b> поддерживаются форматы <code>.doska</code> и <code>.docet</code>.</li>
    </ul>
    """,
    "en": """
    <h2 style="color:#E87D0D;">📐 Guide — Deepline Board</h2>
    <p><b>1. Surfaces & Tools:</b></p>
    <ul>
        <li><b>Chalkboard:</b> uses <i>Chalk</i> and <i>Rag</i>.</li>
        <li><b>Glossy Whiteboard:</b> uses <i>Marker</i> and <i>Sponge</i>.</li>
        <li><b>Grid / Lined / Lime Green:</b> uses <i>Multi-Pencil</i> and <i>Eraser</i>.</li>
        <li><b>Bucket:</b> fills closed shapes or the entire empty board.</li>
    </ul>
    <p><b>2. Math & Shortcuts:</b></p>
    <ul>
        <li><b>Shift + Enter:</b> new line in Text tool (easy fractions).</li>
        <li><b>Ctrl + Z / Ctrl + Y:</b> Undo / Redo step by step.</li>
        <li><b>F3:</b> open this help window.</li>
    </ul>
    """
}

def show_help_dialog(parent, lang: str):
    dlg = QDialog(parent)
    dlg.setWindowTitle("F3 — Инструкция / Help")
    dlg.resize(560, 440)
    layout = QVBoxLayout(dlg)
    browser = QTextBrowser()
    browser.setHtml(HELP_HTML.get(lang, HELP_HTML["ru"]))
    layout.addWidget(browser)
    btn = QPushButton("OK")
    btn.clicked.connect(dlg.accept)
    layout.addWidget(btn)
    dlg.exec()
