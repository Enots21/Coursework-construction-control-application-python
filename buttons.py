"""description: Модуль с фабриками кнопок и шапки для PyQt6.

Подсказки:
- create_header(parent, captions, on_exit) — создаёт горизонтальную шапку с равными по ширине кнопками.
- make_full_width_button(text) — создаёт чёрную кнопку с жирным шрифтом, растягивающуюся по ширине.
"""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QSizePolicy
from PyQt6.QtCore import Qt


# DEFAULT_HEADER_CAPTIONS: подписи кнопок по умолчанию для шапки
# Подсказка: меняйте этот список, чтобы обновить набор кнопок в главной шапке
DEFAULT_HEADER_CAPTIONS: list[str] = [
    "Главная",
    "Проекты",
    "Персонал",
    "Бюджет",
    "Отчёт",
    "Жалобы",
]


def make_full_width_button(text: str) -> QPushButton:
    """Создаёт полноширинную чёрную кнопку с жирным шрифтом."""
    btn = QPushButton(text)
    btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    btn.setMinimumHeight(48)
    return btn


def create_header(parent: QWidget, captions: list[str], on_exit=None, on_click: dict[str, callable] | None = None) -> QWidget:
    """Создаёт горизонтальную шапку с кнопками, равномерно распределёнными по ширине.

    - parent: родительский виджет
    - captions: список подписей кнопок
    - on_exit: опциональный колбэк для кнопки "Выход"
    """
    header = QWidget(parent)
    layout = QHBoxLayout(header)
    layout.setContentsMargins(8, 8, 8, 8)
    layout.setSpacing(8)

    for caption in captions:
        btn = make_full_width_button(caption)
        if on_exit is not None and caption.lower().startswith("выход"):
            btn.clicked.connect(on_exit)
        if on_click and caption in on_click and callable(on_click[caption]):
            btn.clicked.connect(on_click[caption])
        layout.addWidget(btn, 1)

    return header


