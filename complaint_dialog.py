from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox
from PyQt6.QtCore import Qt

class AddComplaintDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить жалобу")
        self.setModal(True)
        self.setStyleSheet("background-color: #ffffff")
        self.setFixedSize(420, 180)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)
        layout.addWidget(QLabel("Тема жалобы:"))
        self.title = QLineEdit()
        self.title.setPlaceholderText("Например: Просрочка поставки")
        layout.addWidget(self.title)
        layout.addWidget(QLabel("Описание:"))
        self.desc = QLineEdit()
        self.desc.setPlaceholderText("Введите суть жалобы")
        layout.addWidget(self.desc)
        row = QHBoxLayout()
        row.addWidget(QLabel("Важность:"))
        self.urgency = QComboBox()
        self.urgency.addItems(["0", "1"])
        row.addWidget(self.urgency)
        row.addStretch(1)
        layout.addLayout(row)
        btns = QHBoxLayout()
        btns.addStretch(1)
        cancel = QPushButton("Отмена")
        ok = QPushButton("Добавить")
        cancel.setStyleSheet("font-weight: 600; padding: 6px 12px; background: #E9ECEF; color: #222222; border: 1px solid #C7CDD3; border-radius: 4px;")
        ok.setStyleSheet("font-weight: 700; padding: 6px 12px; background: #B00020; color: white; border-radius: 4px;")
        btns.addWidget(cancel)
        btns.addWidget(ok)
        layout.addLayout(btns)
        cancel.clicked.connect(self.reject)
        ok.clicked.connect(self._on_accept)
    def _on_accept(self):
        if not self.title.text().strip() or not self.desc.text().strip():
            self.title.setFocus()
            return
        self.accept()
    def get_data(self):
        return self.title.text().strip(), self.desc.text().strip(), int(self.urgency.currentText())
