"""description: Диалог добавления подкатегории (записи work_project) к карточке.

Поля:
- Название (обязательное)
- Описание (необязательное)
- Важность (0/1)
"""

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox
from PyQt6.QtCore import Qt


class AddSubDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить подкатегорию")
        self.setModal(True)
        self.setStyleSheet("border: none; background: transparent; background-color: #ffffff;")
        self.setFixedSize(420, 200)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        # Название
        layout.addWidget(QLabel("Название:"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Например: Фундамент")
        self.name_edit.setStyleSheet("font-weight: 700px; border: none; background: transparent;")
        layout.addWidget(self.name_edit)

        # Описание
        layout.addWidget(QLabel("Описание (необязательно):"))
        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText("Например: Заливка М300")
        self.desc_edit.setStyleSheet("border: none; background: transparent;")
        layout.addWidget(self.desc_edit)

        # Важность
        row = QHBoxLayout()
        row.addWidget(QLabel("Важность:"))
        self.urgency = QComboBox()
        self.urgency.addItems(["0", "1"])  # 0 — обычная, 1 — важно
        row.addWidget(self.urgency)
        row.addStretch(1)
        layout.addLayout(row)

        # Кнопки
        btns = QHBoxLayout()
        btns.addStretch(1)
        cancel = QPushButton("Отмена")
        ok = QPushButton("Добавить")
        # Кнопки чётко видимы на светлом фоне
        cancel.setStyleSheet("font-weight: 600; padding: 6px 12px; background: #E9ECEF; color: #222222; border: 1px solid #C7CDD3; border-radius: 4px;")
        ok.setStyleSheet("font-weight: 700; padding: 6px 12px; background: #006CFF; color: white; border-radius: 4px;")
        btns.addWidget(cancel)
        btns.addWidget(ok)
        layout.addLayout(btns)

        cancel.clicked.connect(self.reject)
        ok.clicked.connect(self._on_accept)

    def _on_accept(self) -> None:
        if not self.name_edit.text().strip():
            self.name_edit.setFocus()
            return
        self.accept()

    def get_values(self) -> tuple[str, str, int]:
        return (
            self.name_edit.text().strip(),
            self.desc_edit.text().strip(),
            int(self.urgency.currentText()),
        )


