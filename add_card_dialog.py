"""description: Диалог добавления карточки (ввод только названия).

Подсказки:
- Вызовите show_add_card_dialog(parent, on_success) чтобы открыть диалог.
- Диалог центрируется относительно активного экрана.
"""

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton
from PyQt6.QtCore import Qt


class AddCardDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить карточку")
        self.setStyleSheet("background: transparent; border: none; background-color: #ffffff")
        self.setModal(True)
        self.setFixedSize(380, 160)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        self.label = QLabel("Введите название карточки:")
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.label.setStyleSheet("font-weight: 700px; border: none; background: transparent;")
        layout.addWidget(self.label)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Например: Рабочие или Дедлайны")
        self.input.setStyleSheet("border: none; background: transparent;")
        self.input.setClearButtonEnabled(True)
        layout.addWidget(self.input)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        self.ok_btn = QPushButton("Добавить")
        self.cancel_btn = QPushButton("Отмена")
        buttons.addStretch(1)
        buttons.addWidget(self.cancel_btn)
        buttons.addWidget(self.ok_btn)
        layout.addLayout(buttons)

        self.cancel_btn.clicked.connect(self.reject)
        self.ok_btn.clicked.connect(self._on_accept)

    def _on_accept(self) -> None:
        text = self.input.text().strip()
        if not text:
            self.input.setFocus()
            return
        self.accept()

    def get_name(self) -> str:
        return self.input.text().strip()


def show_add_card_dialog(parent=None) -> str | None:
    dlg = AddCardDialog(parent)
    # Центрирование относительно родителя
    if parent is not None:
        geo = parent.frameGeometry()
        geo.moveCenter(parent.frameGeometry().center())
        dlg.move(geo.center())
    if dlg.exec() == QDialog.DialogCode.Accepted:
        return dlg.get_name()
    return None


