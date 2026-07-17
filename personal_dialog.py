from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton
from PyQt6.QtCore import Qt

class AddPersonalDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить сотрудника")
        self.setModal(True)
        self.setStyleSheet("background-color: #ffffff")
        self.setFixedSize(420, 160)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        layout.addWidget(QLabel("ФИО:"))
        self.fio = QLineEdit()
        self.fio.setPlaceholderText("Например: Иванов Иван Иванович")
        self.fio.setStyleSheet("font-weight: 700px")
        layout.addWidget(self.fio)
        layout.addWidget(QLabel("Должность:"))
        self.role = QLineEdit()
        self.role.setPlaceholderText("Например: Прораб")
        self.role.setStyleSheet("font-weight: 700px")
        layout.addWidget(self.role)
        # Кнопки
        btns = QHBoxLayout()
        btns.addStretch(1)
        cancel = QPushButton("Отмена")
        ok = QPushButton("Добавить")
        cancel.setStyleSheet("font-weight: 600; padding: 6px 12px; background: #E9ECEF; color: #222222; border: 1px solid #C7CDD3; border-radius: 4px;")
        ok.setStyleSheet("font-weight: 700; padding: 6px 12px; background: #006CFF; color: white; border-radius: 4px;")
        btns.addWidget(cancel)
        btns.addWidget(ok)
        layout.addLayout(btns)
        cancel.clicked.connect(self.reject)
        ok.clicked.connect(self._on_accept)

    def _on_accept(self):
        if not self.fio.text().strip() or not self.role.text().strip():
            self.fio.setFocus()
            return
        self.accept()
    def get_data(self):
        return self.fio.text().strip(), self.role.text().strip()
