"""description: Нижняя панель кнопок (footer) для основного окна.

Подсказки:
- Используйте create_footer(parent) для добавления панели в низ окна.
"""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QSizePolicy
from PyQt6.QtCore import Qt


def _make_footer_button(text: str) -> QPushButton:
    btn = QPushButton(text)
    btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    btn.setMinimumHeight(44)
    return btn


def create_footer(parent: QWidget, on_add=None, on_save=None, on_export=None, on_cancel=None) -> QWidget:
    """Создаёт нижнюю панель с кнопками действия."""
    footer = QWidget(parent)
    layout = QHBoxLayout(footer)
    layout.setContentsMargins(8, 8, 8, 8)
    layout.setSpacing(8)

    buttons = {
        "Добавить": on_add,
        # "Сохранить": on_save,
        # "Экспорт": on_export,
        # "Отмена": on_cancel,
    }
    for caption, handler in buttons.items():
        btn = _make_footer_button(caption)
        if handler:
            btn.clicked.connect(handler)
        layout.addWidget(btn, 1)

    return footer


