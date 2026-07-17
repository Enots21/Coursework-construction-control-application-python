from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton
from PyQt6.QtCore import Qt

class AddBudgetDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить трату в бюджет")
        self.setModal(True)
        self.setStyleSheet("background-color: #ffffff")
        self.setFixedSize(420, 160)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        layout.addWidget(QLabel("Статья/назначение:"))
        self.name = QLineEdit()
        self.name.setPlaceholderText("Например: Материалы")
        layout.addWidget(self.name)
        layout.addWidget(QLabel("Сумма (₽):"))
        self.amount = QLineEdit()
        self.amount.setPlaceholderText("Только число, больше 0")
        layout.addWidget(self.amount)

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

    def _on_accept(self) -> None:
        if not self.name.text().strip():
            self.name.setFocus()
            return
        try:
            value = float(self.amount.text().replace(",", ".").strip())
            if value <= 0:
                self.amount.setFocus()
                return
        except Exception:
            self.amount.setFocus()
            return
        self.accept()
    def get_data(self):
        return self.name.text().strip(), float(self.amount.text().replace(",", ".").strip())
