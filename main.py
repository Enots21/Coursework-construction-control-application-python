"""description: Приложение на PyQt6.

Главное окно автоматически центрируется на активном экране для любых
разрешений и конфигураций нескольких мониторов.

Подсказки:
- Запуск из виртуального окружения: 
  .\\procject_venv\\Scripts\\python.exe .\\main.py
- Центрирование выполняется в showEvent, чтобы учитывать финальную геометрию окна.

Соответствие правилам:
- Используется PyQt6 (строго) и окна центрируются для всех мониторов.
- Стиль и структура приведены к ООП и PEP8.
- Структура проекта описана в project_structure.mdc.
- Все запросы к БД следует фиксировать в datebase/db.py.
"""

import asyncio
import sys  # Для аргументов командной строки и завершения приложения
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
)  # Базовые классы окна и виджеты вкладок
from PyQt6.QtGui import QGuiApplication , QIcon # Для работы с экранами/мониторами и иконками
from PyQt6.QtCore import Qt # Для работы с элементами управления
from buttons import create_header, make_full_width_button, DEFAULT_HEADER_CAPTIONS  # Фабрики и подписи шапки
from go_panel import create_go_panel  # Панель быстрого доступа под шапкой
from scroll_menu import create_scroll_menu  # Панель закзов и дедлайнов строительной фирме
from footer_panel import create_footer  # Нижняя панель кнопок
from add_card_dialog import show_add_card_dialog  # Диалог добавления карточки (ввод названия)
from personal_dialog import AddPersonalDialog
from datebase.db import db, list_teams_sync, add_team_sync, delete_team_sync, list_staff_sync, add_staff_sync, delete_staff_sync, list_budget_sync, add_budget_sync, delete_budget_sync, list_complaints_sync, add_complaint_sync, delete_complaint_sync, count_staff_sync, count_teams_sync, count_complaints_sync, count_work_projects_sync, sum_budget_sync
from budget_dialog import AddBudgetDialog
from complaint_dialog import AddComplaintDialog

class MainWindow(QMainWindow):
    """Главное окно приложения.

    Задача: при открытии окна центрировать его относительно активного экрана,
    учитывая разные разрешения и конфигурации нескольких мониторов.
    """

    def __init__(self) -> None:
        super().__init__()  # Инициализируем родительский QMainWindow

        self.setWindowTitle("Строительный Контроль v1.0")  # Заголовок окна
        self.resize(800, 600)  # Стартовый размер (будет центрироваться на экране)
        self.setWindowIcon(QIcon("img/icons.png"))  # Устанавливаем иконку окна
        # Стиль окна и кнопок: кнопки чёрные, текст белый и жирный, без внешних отступов
        self.setStyleSheet(
            """
            /* Цвет фона всего окна */
            QMainWindow { background-color: #f0f0f0; }

            /* Базовый тёмный цвет текста для основных виджетов */
            QWidget, QLabel, QListWidget, QListWidget::item, QLineEdit, QComboBox, QScrollArea, QDialog {
                color: #222222;
            }

            /* Базовый стиль кнопок: чёрные, белый жирный текст, скругления */
            QPushButton {
                background-color: #000000;
                color: #FFFFFF;
                font-weight: 700; /* жирный */
                font-family: 'Segoe UI', Arial, sans-serif;
                border: none;
                border-radius: 6px;
                padding: 10px 14px;
            }
            QPushButton:hover { background-color: #111111; }
            QPushButton:pressed { background-color: #222222; }
            QPushButton:disabled { background-color: #555555; color: #DDDDDD; }
            """
        )
        
        self.create_menu_bar()  # Инициализируем верхнее таб-меню и задаём центральный виджет

    def showEvent(self, event) -> None:
        """Событие показа окна: центрируем окно в момент, когда его геометрия уже известна.

        Примечание: центрируем именно в showEvent, потому что до показа
        некоторые размеры ещё не финализированы у оконной системы.
        """
        super().showEvent(event)
        self.center_on_current_screen()

    def center_on_current_screen(self) -> None:
        """Центрирует окно на том экране, где оно находится (или на основном, если не удалось определить).

        - Учитывается доступная область экрана (без панели задач и док-панелей).
        - Корректно работает при разных разрешениях и масштабировании DPI.
        """
        # Текущая геометрия рамки окна (включая заголовок/рамки ОС)
        frame_geometry = self.frameGeometry()

        # Пытаемся определить экран по текущей позиции центра окна
        screen = QGuiApplication.screenAt(frame_geometry.center())
        if screen is None:
            # Fallback: основной экран, если координата центра пока не попала ни на один экран
            screen = QGuiApplication.primaryScreen()

        available_rect = screen.availableGeometry()  # Доступная область экрана (без панели задач)

        # Переносим центр рамки окна в центр доступной области
        frame_geometry.moveCenter(available_rect.center())

        # Сдвигаем левый верхний угол окна в вычисленную позицию
        self.move(frame_geometry.topLeft())


    def create_menu_bar(self) -> None:  # Горизонтальная шапка с кнопками на всю ширину
        # Главный контейнер окна: сверху — шапка, ниже — контент
        main_container = QWidget(self)
        main_layout = QVBoxLayout(main_container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Шапка
        header = create_header(
            main_container,
            DEFAULT_HEADER_CAPTIONS,
            on_exit=self.close,
            on_click={
                "Проекты": self._show_projects_view,
                "Главная": self._show_home_view,
                "Персонал": self._show_personal_view,
                "Бюджет": self._show_budget_view,
                "Жалобы": self._show_complaints_view,
                "Отчёт": self._show_report_view,
            },
        )

        # Панель быстрого доступа под шапкой
        go_panel = create_go_panel(main_container)

        # Область контента (большое рабочее поле)
        content = QWidget(main_container)

        self._header = header
        self._main_container = main_container
        self._main_layout = main_layout
        self._footer = create_footer(main_container, on_add=self._on_add_card)

        main_layout.addWidget(header)
        # По умолчанию показываем домашний экран
        self._content_widget = QWidget(main_container)
        self._home_view = QWidget(main_container)
        hv_layout = QVBoxLayout(self._home_view)
        hv_layout.setContentsMargins(0, 0, 0, 0)
        hv_layout.setSpacing(0)
        hv_layout.addWidget(go_panel)
        hv_layout.addWidget(create_scroll_menu(main_container))

        main_layout.addWidget(self._home_view)
        main_layout.addWidget(self._footer)
        self.setCentralWidget(main_container)

    def _clear_center(self):
        if hasattr(self, "_home_view") and self._home_view is not None:
            self._home_view.setParent(None)
            self._home_view.deleteLater()
            self._home_view = None
        if hasattr(self, "_projects_view") and self._projects_view is not None:
            self._projects_view.setParent(None)
            self._projects_view.deleteLater()
            self._projects_view = None
        if hasattr(self, "_personal_view") and self._personal_view is not None:
            self._personal_view.setParent(None)
            self._personal_view.deleteLater()
            self._personal_view = None
        if hasattr(self, "_budget_view") and self._budget_view is not None:
            self._budget_view.setParent(None)
            self._budget_view.deleteLater()
            self._budget_view = None
        if hasattr(self, "_complaints_view") and self._complaints_view is not None:
            self._complaints_view.setParent(None)
            self._complaints_view.deleteLater()
            self._complaints_view = None
        if hasattr(self, "_report_view") and self._report_view is not None:
            self._report_view.setParent(None)
            self._report_view.deleteLater()
            self._report_view = None

    def _show_home_view(self) -> None:
        self._clear_center()
        self._home_view = QWidget(self._main_container)
        hv_layout = QVBoxLayout(self._home_view)
        hv_layout.setContentsMargins(0, 0, 0, 0)
        hv_layout.setSpacing(0)
        hv_layout.addWidget(create_go_panel(self._main_container))
        hv_layout.addWidget(create_scroll_menu(self._main_container))
        self._main_layout.insertWidget(1, self._home_view, 1)

    def _show_projects_view(self) -> None:
        # Список проектов (только удаление)
        from PyQt6.QtWidgets import QListWidget, QListWidgetItem
        import asyncio

        self._clear_center()
        self._projects_view = QWidget(self._main_container)
        pv_layout = QVBoxLayout(self._projects_view)
        pv_layout.setContentsMargins(8, 8, 8, 8)
        pv_layout.setSpacing(8)

        list_widget = QListWidget(self._projects_view)
        # Увеличенный шрифт для элементов списка + прозрачный фон
        list_widget.setStyleSheet(
            "QListWidget { font-weight: 700; color: #222222; background: transparent; border: none; font-size: 18px; }"
        )

        # Загружаем список проектов из БД (синхронно, чтобы UI не блокировался корутинами)
        teams = list_teams_sync()
        if teams:
            for name in teams:
                item = QListWidgetItem(name)
                list_widget.addItem(item)

            # Кнопка удаления выбранного проекта — показываем только если есть элементы
            del_btn = QPushButton("Удалить выбранный")
            del_btn.clicked.connect(lambda: self._delete_selected_project(list_widget))

            pv_layout.addWidget(list_widget, 1)
            pv_layout.addWidget(del_btn)
        else:
            from PyQt6.QtWidgets import QLabel
            empty_lbl = QLabel("Проектов нет. Добавьте карточку через кнопку внизу.")
            empty_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #444444;")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pv_layout.addWidget(empty_lbl, 1)

        self._main_layout.insertWidget(1, self._projects_view, 1)

    def _delete_selected_project(self, list_widget):
        item = list_widget.currentItem()
        if not item:
            return
        name = item.text()
        ok = delete_team_sync(name)
        if ok:
            list_widget.takeItem(list_widget.currentRow())
            if list_widget.count() == 0:
                # Перестроим экран, чтобы показать заглушку
                self._show_projects_view()
    
    def _show_budget_view(self) -> None:
        from PyQt6.QtWidgets import QListWidget, QListWidgetItem, QHBoxLayout
        self._clear_center()
        self._budget_view = QWidget(self._main_container)
        pv_layout = QVBoxLayout(self._budget_view)
        pv_layout.setContentsMargins(8, 8, 8, 8)
        pv_layout.setSpacing(12)
        list_widget = QListWidget(self._budget_view)
        list_widget.setStyleSheet(
            "QListWidget { font-weight: 700; color: #222222; background: transparent; border: none; font-size: 18px; }"
        )
        rows = list_budget_sync()
        if rows:
            for budget_id, name, amount, created_at in rows:
                item = QListWidgetItem(f'{name} — {amount:.2f} ₽')
                item.setData(Qt.ItemDataRole.UserRole, budget_id)
                list_widget.addItem(item)
            del_btn = QPushButton("Удалить выбранную трату")
            def _del():
                item = list_widget.currentItem()
                if not item:
                    return
                budget_id = item.data(Qt.ItemDataRole.UserRole)
                if budget_id and delete_budget_sync(budget_id):
                    list_widget.takeItem(list_widget.currentRow())
            del_btn.clicked.connect(_del)
            pv_layout.addWidget(list_widget, 1)
            pv_layout.addWidget(del_btn)
        else:
            from PyQt6.QtWidgets import QLabel
            empty_lbl = QLabel("Бюджет еще не организован.")
            empty_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #444444;")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pv_layout.addWidget(empty_lbl, 1)
        add_btn = QPushButton("Добавить трату")
        add_btn.setStyleSheet("font-weight: 700; padding: 6px 12px; background: #006CFF; color: white; border-radius: 4px;")
        def _on_add():
            dlg = AddBudgetDialog(self)
            if dlg.exec():
                name, amount = dlg.get_data()
                if name and amount and add_budget_sync(name, amount):
                    self._show_budget_view()  # перерисовать
        add_btn.clicked.connect(_on_add)
        pv_layout.addWidget(add_btn)
        self._main_layout.insertWidget(1, self._budget_view, 1)


    def _show_personal_view(self) -> None:
        from PyQt6.QtWidgets import QListWidget, QListWidgetItem, QHBoxLayout
        self._clear_center()
        self._personal_view = QWidget(self._main_container)
        pv_layout = QVBoxLayout(self._personal_view)
        pv_layout.setContentsMargins(8, 8, 8, 8)
        pv_layout.setSpacing(12)
        list_widget = QListWidget(self._personal_view)
        list_widget.setStyleSheet(
            "QListWidget { font-weight: 700; color: #222222; background: transparent; border: none; font-size: 18px; }"
        )
        staff = list_staff_sync()
        if staff:
            for staff_id, name, role, created_at in staff:
                item = QListWidgetItem(f'{name} — {role}')
                item.setData(Qt.ItemDataRole.UserRole, staff_id)
                list_widget.addItem(item)
            del_btn = QPushButton("Удалить выбранного")
            def _del():
                item = list_widget.currentItem()
                if not item:
                    return
                staff_id = item.data(Qt.ItemDataRole.UserRole)
                if staff_id and delete_staff_sync(staff_id):
                    list_widget.takeItem(list_widget.currentRow())
            del_btn.clicked.connect(_del)
            pv_layout.addWidget(list_widget, 1)
            pv_layout.addWidget(del_btn)
        else:
            from PyQt6.QtWidgets import QLabel
            empty_lbl = QLabel("Сотрудников нет. Добавьте персонал через кнопку внизу.")
            empty_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #444444;")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pv_layout.addWidget(empty_lbl, 1)
        add_btn = QPushButton("Добавить персонал")
        add_btn.setStyleSheet("font-weight: 700; padding: 6px 12px; background: #006CFF; color: white; border-radius: 4px;")
        def _on_add():
            dlg = AddPersonalDialog(self)
            if dlg.exec():
                fio, role = dlg.get_data()
                if fio and role and add_staff_sync(fio, role):
                    self._show_personal_view()  # перерисовать
        add_btn.clicked.connect(_on_add)
        pv_layout.addWidget(add_btn)
        self._main_layout.insertWidget(1, self._personal_view, 1)

    def _show_complaints_view(self) -> None:
        from PyQt6.QtWidgets import QListWidget, QListWidgetItem, QHBoxLayout
        self._clear_center()
        self._complaints_view = QWidget(self._main_container)
        pv_layout = QVBoxLayout(self._complaints_view)
        pv_layout.setContentsMargins(8, 8, 8, 8)
        pv_layout.setSpacing(12)
        list_widget = QListWidget(self._complaints_view)
        list_widget.setStyleSheet(
            "QListWidget { font-weight: 700; color: #B00020; background: transparent; border: none; font-size: 18px; }"
        )
        rows = list_complaints_sync()
        if rows:
            for cid, title, desc, status, urgency, created_at in rows:
                badge = "!!" if urgency else "  "
                item = QListWidgetItem(f'{badge} {title}: {desc}')
                item.setData(Qt.ItemDataRole.UserRole, cid)
                list_widget.addItem(item)
            del_btn = QPushButton("Удалить выбранную жалобу")
            def _del():
                item = list_widget.currentItem()
                if not item:
                    return
                cid = item.data(Qt.ItemDataRole.UserRole)
                if cid and delete_complaint_sync(cid):
                    list_widget.takeItem(list_widget.currentRow())
            del_btn.clicked.connect(_del)
            pv_layout.addWidget(list_widget, 1)
            pv_layout.addWidget(del_btn)
        else:
            from PyQt6.QtWidgets import QLabel
            empty_lbl = QLabel("Нет жалоб. Всё отлично!")
            empty_lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #B00020;")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pv_layout.addWidget(empty_lbl, 1)
        add_btn = QPushButton("Добавить жалобу")
        add_btn.setStyleSheet("font-weight: 700; padding: 6px 12px; background: #B00020; color: white; border-radius: 4px;")
        def _on_add():
            dlg = AddComplaintDialog(self)
            if dlg.exec():
                title, desc, urg = dlg.get_data()
                if title and desc and add_complaint_sync(title, desc, urg):
                    self._show_complaints_view()
        add_btn.clicked.connect(_on_add)
        pv_layout.addWidget(add_btn)
        self._main_layout.insertWidget(1, self._complaints_view, 1)

    def _show_report_view(self) -> None:
        from PyQt6.QtWidgets import QLabel, QHBoxLayout, QWidget
        self._clear_center()
        self._report_view = QWidget(self._main_container)
        layout = QVBoxLayout(self._report_view)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        header = QLabel("📋 Отчёт по проекту")
        header.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        header.setStyleSheet("font-size: 22px; font-weight: 800; margin-bottom:18px;")
        layout.addWidget(header)
        metrics = [
            ("Персонал", count_staff_sync()),
            ("Проекты", count_teams_sync()),
            ("Карточек (задач)", count_work_projects_sync()),
            ("Жалобы", count_complaints_sync()),
            ("Бюджет (₽)", sum_budget_sync()),
        ]
        items = QWidget()
        items_l = QVBoxLayout(items)
        items_l.setContentsMargins(0,0,0,0)
        for label, value in metrics:
            lbl = QLabel(f"{label}: <b>{value}</b>")
            lbl.setStyleSheet("font-size: 17px; margin-bottom: 8px;")
            items_l.addWidget(lbl)
        layout.addWidget(items)
        self._main_layout.insertWidget(1, self._report_view, 1)

    def _on_add_card(self) -> None:
        """Открывает диалог добавления карточки и сохраняет только название в БД."""
        name = show_add_card_dialog(self)
        if not name:
            return
        # Сохраняем карточку; при успехе обновим текущий экран
        ok = add_team_sync(name)
        if ok:
            # Если сейчас на экране проекты — обновим их список, иначе обновим домашний экран
            if hasattr(self, "_projects_view") and self._projects_view is not None:
                self._show_projects_view()
            else:
                self._show_home_view()

    def _make_full_width_button(self, text: str) -> QPushButton:  # Поддержка совместимости
        return make_full_width_button(text)



def main() -> int:
    """Точка входа в приложение.

    Возвращает код завершения процесса.
    """
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()  # Показываем окно (центрирование выполняется в showEvent)
    return app.exec()  # Запускаем главный цикл событий


if __name__ == "__main__":
    result = asyncio.run(db.create_tables())

    if result:
        print("Таблицы созданы")
    else:
        print("Таблицы не созданы")
    sys.exit(main())