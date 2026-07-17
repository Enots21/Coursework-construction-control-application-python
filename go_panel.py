"""description: Панель быстрого доступа под шапкой.

Отображает компактные карточки-метрики в одной строке:
- 5 проектов в работе
- 2 просроч. задачи
- 42 млн ₽ бюджет
- 12 задач сегодня

Подсказки:
- Используйте create_go_panel(parent) для вставки панели в любое место интерфейса.
"""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QSizePolicy
from PyQt6.QtCore import Qt, QTimer
from datebase.db import list_teams_sync, use_list_pr, count_overdue_tasks_sync, sum_budget_sync, count_today_tasks_sync



def _label_panel(title: str, subtitle: str | None = None) -> QLabel:
    label = QLabel(title)
    label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    label.setStyleSheet("font-size: 16px; font-weight: 700; color: #222222;")
    return label

def _metric_card(title: str, subtitle: str) -> QWidget:
    """Создаёт текстовую метрику без видимой карточки (только текст)."""
    card = QWidget()
    card.setStyleSheet(
        """
        QWidget { background-color: transparent; border-right: 3px solid #e0e0e0;}
        QLabel { color: #222222; font-family: 'Segoe UI', Arial, sans-serif; }
        """
    )  # Прозрачный фон контейнера, чтобы была видна только типографика
    # Растягиваем контейнер по ширине колонки
    card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    layout = QVBoxLayout(card)
    layout.setContentsMargins(0, 0, 0, 0)  # Без внешних полей — компактное размещение текста
    layout.setSpacing(0)

    title_lbl = QLabel(title)
    title_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    title_lbl.setStyleSheet("font-size: 16px; font-weight: 700;")
    title_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    subtitle_lbl = QLabel(subtitle)
    subtitle_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    subtitle_lbl.setStyleSheet("font-size: 12px; color: #555555;")
    subtitle_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    subtitle_lbl.setStyleSheet("margin-bottom: 10px;") # Отспуп снизу пробел

    layout.addWidget(title_lbl)
    layout.addWidget(subtitle_lbl)
    return card


def create_go_panel(parent: QWidget) -> QWidget:
    """Строит панель быстрого доступа: заголовок сверху, ниже строка карточек."""
    panel = QWidget(parent)
    main = QVBoxLayout(panel)
    main.setContentsMargins(8, 8, 8, 0)
    main.setSpacing(8)

    # Заголовок сверху
    title = _label_panel("Панель быстрого доступа")
    title.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter)
    main.addWidget(title)

    # Ряд карточек
    row = QHBoxLayout()
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(12)

    # Вспомогатель: создаёт метрику и возвращает (виджет, ярлык для числа)
    def _make_live_metric(initial_value: str, subtitle: str) -> tuple[QWidget, QLabel]:
        card = QWidget()
        card.setStyleSheet(
            """
            QWidget { background-color: transparent; border-right: 3px solid #e0e0e0; }
            QLabel { color: #222222; font-family: 'Segoe UI', Arial, sans-serif; }
            """
        )
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        title_lbl = QLabel(initial_value)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        title_lbl.setStyleSheet("font-size: 16px; font-weight: 700;")
        subtitle_lbl = QLabel(subtitle)
        subtitle_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        subtitle_lbl.setStyleSheet("font-size: 12px; color: #555555; margin-bottom: 10px;")
        lay.addWidget(title_lbl)
        lay.addWidget(subtitle_lbl)
        return card, title_lbl

    # Начальные значения
    try:
        teams = list_teams_sync()
        prod = use_list_pr()
    except Exception:
        teams, prod = [], []

    teams_card, teams_value_lbl = _make_live_metric(f"{len(teams)}", "в работе")
    row.addWidget(teams_card, 1)
    overdue_card, overdue_value_lbl = _make_live_metric(str(count_overdue_tasks_sync()), "задачи")
    row.addWidget(overdue_card, 1)
    budget_card, budget_value_lbl = _make_live_metric(f"{sum_budget_sync() / 1_000_000:.0f} млн ₽", "бюджет")
    row.addWidget(budget_card, 1)
    prod_card, prod_value_lbl = _make_live_metric(f"{count_today_tasks_sync()}", "сегодня")
    row.addWidget(prod_card, 1)

    # Таймер обновления метрик
    def _refresh_metrics():
        try:
            t = list_teams_sync()
        except Exception:
            t = []
        try:
            p = use_list_pr()
        except Exception:
            p = []
        try:
            overdue = count_overdue_tasks_sync()
        except Exception:
            overdue = 0
        try:
            budget = sum_budget_sync()
        except Exception:
            budget = 0
        try:
            today = count_today_tasks_sync()
        except Exception:
            today = 0
        teams_value_lbl.setText(f"{len(t)}")
        overdue_value_lbl.setText(str(overdue))
        budget_value_lbl.setText(f"{budget / 1_000_000:.0f} млн ₽")
        prod_value_lbl.setText(f"{today}")

    timer = QTimer(panel)
    timer.setInterval(2000)  # обновлять раз в 2 секунды
    timer.timeout.connect(_refresh_metrics)
    timer.start()
    main.addLayout(row)
    return panel


