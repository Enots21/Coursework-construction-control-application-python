"""description: Панель закзов и дедлайнов строительной фирме

Отображает компактные карточки-метрики в одной строке:
- Ближайшие заказы
- Ближайшие дедлайны
- Ближайшие сроки выполнения
- Ближайшие сроки оплаты
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea, QSizePolicy, QHBoxLayout, QPushButton
from PyQt6.QtCore import Qt
from datebase.db import db, list_teams_sync, list_work_projects_sync, add_work_project_sync
from add_sub_dialog import AddSubDialog



def create_scroll_menu(parent: QWidget) -> QWidget:
    """Горизонтальная прокручиваемая полоса карточек (без серого фона позади)."""
    scroll_area = QScrollArea(parent)
    scroll_area.setWidgetResizable(True)
    scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    # Полностью прозрачный фон, убираем рамку
    scroll_area.setStyleSheet(
        """
        QScrollArea { background: transparent; border: none; }
        QScrollArea > QWidget { background: transparent; }
        QScrollArea > QWidget > QWidget { background: transparent; }
        """
    )
    scroll_area.viewport().setStyleSheet("background: transparent;")

    # Обёртка с заголовком и полосой карточек
    wrapper = QWidget()
    wrapper_layout = QVBoxLayout(wrapper)
    wrapper_layout.setContentsMargins(0, 0, 0, 0)
    wrapper_layout.setSpacing(6)

    # Горизонтальная линия карточек внутри отдельного виджета
    row_container = _build_horizontal_cards(wrapper)
    wrapper_layout.addWidget(row_container)

    scroll_area.setWidget(wrapper)
    return scroll_area


def _build_horizontal_cards(parent: QWidget) -> QWidget:
    from PyQt6.QtWidgets import QHBoxLayout

    container = QWidget(parent)
    layout = QHBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(12)

    # Пример карточек в стиле блоков со списками
    teams = list_teams_sync()
    if teams:
        for team in teams:
            layout.addWidget(_card_with_list(team, []))
        # Оставляем пространство справа от карточек
        layout.addStretch(1)
    else:
        # Центрируем сообщение по центру доступной области (и по горизонтали, и по вертикали)
        empty = QWidget(parent)
        empty.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        v = QVBoxLayout(empty)
        v.setContentsMargins(0, 0, 0, 0)
        v.addStretch(1)
        no_teams_lbl = QLabel("Карточек нету, но будет!")
        # Центрирование через CSS (Qt StyleSheets): qproperty-alignment
        no_teams_lbl.setStyleSheet(
            "font-size: 14px; font-weight: 700; color: #222222; qproperty-alignment: 'AlignCenter';"
        )
        v.addWidget(no_teams_lbl, 0, Qt.AlignmentFlag.AlignCenter)
        v.addStretch(1)
        # Растяжки слева и справа для горизонтального центрирования
        layout.addStretch(1)
        layout.addWidget(empty)
        layout.addStretch(1)
    return container


def _card_with_list(title: str, items: list[str]) -> QWidget:
    from PyQt6.QtWidgets import QVBoxLayout

    card = QWidget()
    # Фиксированная ширина карточки — визуально умещается около 3 карточек на средних экранах
    card.setFixedWidth(300) # Ширина карточки
    card.setStyleSheet(
        """
        QWidget { background-color: #ffffff; border: 1px solid #e0e0e0; border-radius: 10px; }
        QLabel { color: #222222; font-family: 'Segoe UI', Arial, sans-serif; }
        """
    )

    layout = QVBoxLayout(card)
    layout.setContentsMargins(16, 12, 16, 12) # Отступы от края карточки
    layout.setSpacing(2) # Расстояние между элементами внутри карточки

    # Заголовок + кнопка удаления в одной строке
    header_row = QHBoxLayout()
    header_row.setContentsMargins(0, 0, 0, 0)
    header_row.setSpacing(6)

    title_lbl = QLabel(title)
    # Центрируем заголовок и включаем перенос длинных строк
    title_lbl.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter)
    title_lbl.setWordWrap(True)
    title_lbl.setStyleSheet("font-size: 14px; font-weight: 700; padding-top: 4px; border-top: 1px solid #eaeaea; margin: 0;")

    header_row.addWidget(title_lbl, 1)
    layout.addLayout(header_row)

    # Прокручиваемая область для пунктов: видимы ~5 строк, дальше листаем вниз
    items_scroll = QScrollArea(card)
    items_scroll.setWidgetResizable(True)
    items_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    items_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    items_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")  # без рамки и фона

    # Контент прокрутки
    inner = QWidget()
    inner_layout = QVBoxLayout(inner)
    inner_layout.setContentsMargins(0, 0, 0, 0)
    inner_layout.setSpacing(4)

    # Загружаем фактические подкатегории для карточки (если есть)
    entries = list_work_projects_sync(title)
    if entries:
        for number, name, description, urgency, created_at in entries:  # уже по убыванию number
            line = f"• [{'!' if urgency else ' '}] {name} — {description}"
            item_lbl = QLabel(line)
            item_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            item_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #333333; font-family: 'Segoe UI', Arial, sans-serif;")
            inner_layout.addWidget(item_lbl)
        # Кнопка добавления внизу списка
        add_btn = QPushButton("Добавить данные")
        add_btn.setStyleSheet("font-size: 12px; padding: 6px 10px; background-color: #006CFF; color: #ffffff; border-radius: 4px;")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        def _on_add_entry():
            dlg = AddSubDialog(card)
            if dlg.exec():
                name, desc, urg = dlg.get_values()
                if add_work_project_sync(title, name, desc, urg):
                    # Перестроим: очистим и заново заполним список
                    for i in reversed(range(inner_layout.count())):
                        w = inner_layout.itemAt(i).widget()
                        if w is not None:
                            w.setParent(None)
                    refreshed = list_work_projects_sync(title)
                    for number, name, description, urgency, created_at in refreshed:  # новые сверху
                        line = f"• [{'!' if urgency else ' '}] {name} — {description}"
                        lab = QLabel(line)
                        lab.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                        lab.setStyleSheet("font-size: 14px; font-weight: 600; color: #333333; font-family: 'Segoe UI', Arial, sans-serif;")
                        inner_layout.addWidget(lab)
                    inner_layout.addWidget(add_btn)
                    # Прокрутка к началу (новые сверху)
                    items_scroll.verticalScrollBar().setValue(0)
        add_btn.clicked.connect(_on_add_entry)
        inner_layout.addWidget(add_btn)
    else:
        # Нет записей — большая кнопка-плюс по центру
        plus_btn = QPushButton("+")
        plus_btn.setFixedSize(64, 64)
        plus_btn.setStyleSheet("font-size: 28px; font-weight: 900; border-radius: 32px; background-color: #006CFF; color: white; border: none;")
        def _on_plus():
            dlg = AddSubDialog(card)
            if dlg.exec():
                name, desc, urg = dlg.get_values()
                if add_work_project_sync(title, name, desc, urg):
                    # После добавления обновим контент на список записей
                    for i in reversed(range(inner_layout.count())):
                        w = inner_layout.itemAt(i).widget()
                        if w is not None:
                            w.setParent(None)
                    refreshed = list_work_projects_sync(title)
                    for number, name, description, urgency, created_at in refreshed:  # новые сверху
                        line = f"• [{'!' if urgency else ' '}] {name} — {description}"
                        lab = QLabel(line)
                        lab.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                        lab.setStyleSheet("font-size: 14px; font-weight: 600; color: #333333; font-family: 'Segoe UI', Arial, sans-serif;")
                        inner_layout.addWidget(lab)
                    add_btn2 = QPushButton("Добавить данные")
                    add_btn2.setStyleSheet("font-size: 12px; padding: 6px 10px; background-color: #006CFF; color: #ffffff; border-radius: 4px;")
                    add_btn2.setCursor(Qt.CursorShape.PointingHandCursor)
                    add_btn2.clicked.connect(_on_plus)
                    inner_layout.addWidget(add_btn2)
                    # Прокрутка к началу (новые сверху)
                    items_scroll.verticalScrollBar().setValue(0)
        plus_btn.clicked.connect(_on_plus)
        cent = QWidget()
        cent_l = QVBoxLayout(cent)
        cent_l.setContentsMargins(0, 32, 0, 32)
        cent_l.addStretch(1)
        cent_l.addWidget(plus_btn, 0, Qt.AlignmentFlag.AlignHCenter)
        cent_l.addStretch(1)
        inner_layout.addWidget(cent)

    inner_layout.addStretch(1)
    items_scroll.setWidget(inner)

    # Ограничиваем высоту области пунктов примерно под 5 строк
    approx_item_height = 45  # px, приблизительно для 12px текста
    visible_rows = 5 # Количество видимых строк
    items_scroll.setFixedHeight(visible_rows * approx_item_height + (visible_rows - 1) * inner_layout.spacing())
    # items_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; font-size: 12px; color: #333333; }")


    layout.addWidget(items_scroll)

    return card