# description: Журнал запросов к базе данных
# Подсказка: добавляйте по одной записи на строку. Можно использовать JSON.
# Пример: {"ts":"2025-10-19T12:00:00+03:00","query":"SELECT 1","result":"ok"}
import sqlite3
import aiosqlite

class DataBase:
    def __init__(self, db_name):
        """
        Инициализирует объект доступа к БД.

        :param db_name: Путь к файлу SQLite.
        """
        self.db_name = db_name
        self.conn = None

    async def connect(self):  # connect to database
        """Устанавливает асинхронное соединение с БД SQLite."""
        self.conn = await aiosqlite.connect(self.db_name)
        # Включаем поддержку внешних ключей для текущего соединения
        await self.conn.execute("PRAGMA foreign_keys = ON;")

    async def disconnect(self):  # disconnect from database
        """Закрывает соединение с БД, если оно открыто."""
        if self.conn:
            await self.conn.close()

    async def execute_query(self, query, *args):  # Запрос базы данных
        """
        Выполняет SQL-запрос и возвращает выборку (fetchall).

        :param query: SQL строка
        :param args: Параметры запроса (кортеж/список)
        :return: Список кортежей с результатами
        """
        if self.conn is None:
            await self.connect()
        async with self.conn.cursor() as cursor:
            await cursor.execute(query, *args)
            result = await cursor.fetchall()
        await self.conn.commit()

        return result

    async def list_teams(self): # Список Карточек
        if self.conn is None:
            await self.connect()

        result = await self.execute_query('''
            SELECT name FROM teams
        ''')

        if result:
            return [row[0] for row in result]
        else:
            return []

    async def add_team(self, name, description: str = "") -> bool:  # Добавление Карточки (описание опционально)
        if self.conn is None:
            await self.connect()

        try:
            # Вставка данных: используем cursor.execute и явный commit
            async with self.conn.cursor() as cursor:
                await cursor.execute(
                    '''INSERT INTO teams (name, description, created_at) VALUES (?, ?, datetime('now'))''',
                    (name, description),
                )
            await self.conn.commit()
            return True
        except Exception as e:
            # Логируем и возвращаем False, чтобы вызывающая сторона могла отреагировать
            print(f"ERROR add_team: {e}")
            return False

    async def create_tables(self):  # Создание таблиц
        if self.conn is None:
            await self.connect()

        # Создание таблицы карточек (команд/проектных карточек)
        await self.execute_query('''
            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        ''')

        # Таблица записей, привязанная к карточке из teams
        await self.execute_query('''
            CREATE TABLE IF NOT EXISTS work_project (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                team_id INTEGER NOT NULL,
                number INTEGER NOT NULL,              -- порядковый номер записи внутри карточки
                name TEXT NOT NULL,                   -- название записи
                description TEXT NOT NULL,            -- описание записи
                urgency INTEGER NOT NULL CHECK (urgency IN (0,1)), -- важность 0/1
                created_at TEXT NOT NULL,             -- дата создания
                FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
            )
        ''')

        # Миграция: гарантируем наличие нужных колонок в work_project
        cols = await self.execute_query("PRAGMA table_info(work_project)")
        col_names = {row[1] for row in cols}  # row[1] = name
        async with self.conn.cursor() as cur:
            # Если нет столбца team_id — пробуем безопасно добавить
            if 'team_id' not in col_names:
                # Проверяем, пуста ли таблица — если пуста, переcоздадим корректно
                count_rows = await self.execute_query('SELECT COUNT(*) FROM work_project')
                count = count_rows[0][0] if count_rows else 0
                if count == 0:
                    await cur.execute('DROP TABLE work_project')
                    await self.conn.commit()
                    await self.execute_query('''
                        CREATE TABLE IF NOT EXISTS work_project (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            team_id INTEGER NOT NULL,
                            number INTEGER NOT NULL,
                            name TEXT NOT NULL,
                            description TEXT NOT NULL,
                            urgency INTEGER NOT NULL CHECK (urgency IN (0,1)),
                            created_at TEXT NOT NULL,
                            FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
                        )
                    ''')
                    # Обновляем список колонок после пересоздания
                    cols = await self.execute_query("PRAGMA table_info(work_project)")
                    col_names = {row[1] for row in cols}
                else:
                    # Таблица не пуста — мягкая миграция: добавляем столбец без FK
                    await cur.execute("ALTER TABLE work_project ADD COLUMN team_id INTEGER")
            if 'number' not in col_names:
                await cur.execute("ALTER TABLE work_project ADD COLUMN number INTEGER NOT NULL DEFAULT 1")
            if 'urgency' not in col_names:
                await cur.execute("ALTER TABLE work_project ADD COLUMN urgency INTEGER NOT NULL DEFAULT 0")
            if 'created_at' not in col_names:
                await cur.execute("ALTER TABLE work_project ADD COLUMN created_at TEXT NOT NULL DEFAULT (datetime('now'))")
        await self.conn.commit()

        # Индекс уникальности пары (team_id, number) для порядка записей
        await self.execute_query(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_work_project_team_number ON work_project(team_id, number)"
        )

        # Дополнительные домены: персонал, бюджет, жалобы
        await self.execute_query('''
            CREATE TABLE IF NOT EXISTS staff (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        ''')

        await self.execute_query('''
            CREATE TABLE IF NOT EXISTS budget (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                created_at TEXT NOT NULL
            )
        ''')

        await self.execute_query('''
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                urgency INTEGER NOT NULL CHECK (urgency IN (0,1)),
                created_at TEXT NOT NULL
            )
        ''')

        return True

    async def get_team_id(self, team_name: str) -> int | None:
        """Возвращает id карточки по имени или None, если не найдено."""
        if self.conn is None:
            await self.connect()
        rows = await self.execute_query('SELECT id FROM teams WHERE name = ?', (team_name,))
        return rows[0][0] if rows else None

    async def add_work_project(self, team_name: str, name: str, description: str, urgency: int) -> bool:
        """Добавляет запись к карточке из teams.

        - team_name: имя карточки (teams.name)
        - name: название записи
        - description: описание записи
        - urgency: важность 0 или 1
        - number: вычисляется автоматически как max(number)+1 для team_id
        """
        if self.conn is None:
            await self.connect()

        team_id = await self.get_team_id(team_name)
        if team_id is None:
            return False

    async def list_get_team(self, team_name: str) -> list[tuple[int, str, str, int, str]]:
        """Возвращает все записи (number, name, description, urgency, created_at) для карточки team_name.

        Порядок: новые сверху (ORDER BY number DESC).
        """
        if self.conn is None:
            await self.connect()
        team_id = await self.get_team_id(team_name)
        if team_id is None:
            return []
        rows = await self.execute_query(
            'SELECT number, name, description, urgency, created_at FROM work_project WHERE team_id = ? ORDER BY number DESC',
            (team_id,),
        )
        return rows


db = DataBase('database.db')


async def delete_team(name: str) -> bool:
    """Удаляет карточку/команду по имени.

    Возвращает True при успешном удалении.
    """
    if db.conn is None:
        await db.connect()
    try:
        async with db.conn.cursor() as cursor:
            await cursor.execute('DELETE FROM teams WHERE name = ?', (name,))
        await db.conn.commit()
        return True
    except Exception as e:
        print(f"ERROR delete_team: {e}")
        return False

# -------- Синхронные обёртки (sqlite3) для безопасного использования в PyQt6 UI -------- #

def list_teams_sync() -> list[str]:
    """Синхронная выборка имён карточек/команд."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute("SELECT name FROM teams")
        rows = cur.fetchall()
        conn.close()
        return [row[0] for row in rows]
    except Exception as e:
        print(f"ERROR list_teams_sync: {e}")
        return []


def add_team_sync(name: str, description: str = "") -> bool:
    """Синхронное добавление карточки/команды (только имя и опционально описание)."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO teams (name, description, created_at) VALUES (?, ?, datetime('now'))",
            (name, description),
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR add_team_sync: {e}")
        return False


def delete_team_sync(name: str) -> bool:
    """Синхронное удаление карточки/команды по имени."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        # Включаем каскадное удаление по внешним ключам
        cur.execute('PRAGMA foreign_keys = ON;')
        cur.execute("DELETE FROM teams WHERE name = ?", (name,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR delete_team_sync: {e}")
        return False

# -------- Доп. sync-хелперы: staff, budget, complaints, CSV export -------- #

def list_staff_sync() -> list[tuple[int, str, str, str]]:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT id, name, role, created_at FROM staff ORDER BY id DESC')
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print(f"ERROR list_staff_sync: {e}")
        return []

def add_staff_sync(name: str, role: str) -> bool:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute("INSERT INTO staff(name, role, created_at) VALUES (?, ?, datetime('now'))", (name, role))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR add_staff_sync: {e}")
        return False

def delete_staff_sync(staff_id: int) -> bool:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('DELETE FROM staff WHERE id = ?', (staff_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR delete_staff_sync: {e}")
        return False

def list_budget_sync() -> list[tuple[int, str, float, str]]:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT id, name, amount, created_at FROM budget ORDER BY id DESC')
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print(f"ERROR list_budget_sync: {e}")
        return []

def add_budget_sync(name: str, amount: float) -> bool:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute("INSERT INTO budget(name, amount, created_at) VALUES (?, ?, datetime('now'))", (name, amount))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR add_budget_sync: {e}")
        return False

def delete_budget_sync(budget_id: int) -> bool:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('DELETE FROM budget WHERE id = ?', (budget_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR delete_budget_sync: {e}")
        return False

def list_complaints_sync() -> list[tuple[int, str, str, int, str]]:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT id, title, description, urgency, created_at FROM complaints ORDER BY id DESC')
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print(f"ERROR list_complaints_sync: {e}")
        return []

def add_complaint_sync(title: str, description: str, urgency: int) -> bool:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO complaints(title, description, urgency, created_at) VALUES (?, ?, ?, datetime('now'))",
            (title, description, int(urgency)),
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR add_complaint_sync: {e}")
        return False

def delete_complaint_sync(complaint_id: int) -> bool:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('DELETE FROM complaints WHERE id = ?', (complaint_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR delete_complaint_sync: {e}")
        return False

def export_table_to_csv_sync(filename: str, headers: list[str], rows: list[tuple]) -> bool:
    """Экспортирует данные в CSV в кодировке UTF-8 с заголовками."""
    try:
        import csv
        with open(filename, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(headers)
            writer.writerows(rows)
        return True
    except Exception as e:
        print(f"ERROR export_table_to_csv_sync: {e}")
        return False

def sum_budget_sync() -> float:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT COALESCE(SUM(amount), 0) FROM budget')
        total = cur.fetchone()[0] or 0.0
        conn.close()
        return float(total)
    except Exception as e:
        print(f"ERROR sum_budget_sync: {e}")
        return 0.0

def count_complaints_sync() -> tuple[int, int]:
    """Возвращает (все жалобы, срочные жалобы)."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*) FROM complaints')
        all_cnt = cur.fetchone()[0] or 0
        cur.execute('SELECT COUNT(*) FROM complaints WHERE urgency = 1')
        urgent_cnt = cur.fetchone()[0] or 0
        conn.close()
        return int(all_cnt), int(urgent_cnt)
    except Exception as e:
        print(f"ERROR count_complaints_sync: {e}")
        return 0, 0

def count_work_projects_sync() -> int:
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*) FROM work_project')
        n = cur.fetchone()[0] or 0
        conn.close()
        return int(n)
    except Exception as e:
        print(f"ERROR count_work_projects_sync: {e}")
        return 0

def count_staff_sync() -> int:
    """Считает количество сотрудников (таблица staff)."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*) FROM staff')
        n = cur.fetchone()[0] or 0
        conn.close()
        return int(n)
    except Exception as e:
        print(f"ERROR count_staff_sync: {e}")
        return 0

def count_teams_sync() -> int:
    """Считает количество карточек/проектов (таблица teams)."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*) FROM teams')
        n = cur.fetchone()[0] or 0
        conn.close()
        return int(n)
    except Exception as e:
        print(f"ERROR count_teams_sync: {e}")
        return 0

def use_list_pr() -> list[tuple[str, int, str, str, int, str]]:
    """Возвращает список всех подкатегорий (work_project) по всем карточкам.

    Порядок: по имени карточки (A→Я), внутри — новые сверху (number DESC).
    Возвращаемые кортежи: (team_name, number, name, description, urgency, created_at)
    """
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('PRAGMA foreign_keys = ON;')
        cur.execute(
            """
            SELECT t.name AS team_name,
                   wp.number,
                   wp.name,
                   wp.description,
                   wp.urgency,
                   wp.created_at
            FROM work_project AS wp
            JOIN teams AS t ON wp.team_id = t.id
            ORDER BY team_name COLLATE NOCASE ASC, wp.number DESC
            """
        )
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print(f"ERROR use_list_pr: {e}")
        return []
    
# -------- Синхронные обёртки для work_project -------- #

def add_work_project_sync(team_name: str, name: str, description: str, urgency: int) -> bool:
    """Синхронно добавляет запись к карточке team_name."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        # Включаем FK
        cur.execute('PRAGMA foreign_keys = ON;')
        # Находим team_id
        cur.execute('SELECT id FROM teams WHERE name = ?', (team_name,))
        row = cur.fetchone()
        if not row:
            conn.close()
            return False
        team_id = row[0]
        # Следующий номер записи
        cur.execute('SELECT COALESCE(MAX(number), 0) + 1 FROM work_project WHERE team_id = ?', (team_id,))
        next_number = cur.fetchone()[0]
        # Вставка
        cur.execute(
            """
            INSERT INTO work_project (team_id, number, name, description, urgency, created_at)
            VALUES (?, ?, ?, ?, ?, datetime('now'))
            """,
            (team_id, next_number, name, description, int(urgency)),
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"ERROR add_work_project_sync: {e}")
        return False


def list_work_projects_sync(team_name: str) -> list[tuple[int, str, str, int, str]]:
    """Синхронно возвращает список записей для карточки team_name.

    Возвращает кортежи: (number, name, description, urgency, created_at)
    """
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute('SELECT id FROM teams WHERE name = ?', (team_name,))
        row = cur.fetchone()
        if not row:
            conn.close()
            return []
        team_id = row[0]
        cur.execute(
            'SELECT number, name, description, urgency, created_at FROM work_project WHERE team_id = ? ORDER BY number DESC',
            (team_id,),
        )
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print(f"ERROR list_work_projects_sync: {e}")
        return []

def count_overdue_tasks_sync() -> int:
    """Считает количество просроченных задач (created_at < сегодня -3 дня и urgency=1)."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) FROM work_project
            WHERE urgency=1 AND date(created_at) < date('now', '-3 days')
        """)
        n = cur.fetchone()[0] or 0
        conn.close()
        return int(n)
    except Exception as e:
        print(f"ERROR count_overdue_tasks_sync: {e}")
        return 0

def count_today_tasks_sync() -> int:
    """Считает количество задач, добавленных сегодня."""
    try:
        conn = sqlite3.connect(db.db_name)
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) FROM work_project
            WHERE date(created_at) = date('now')
        """)
        n = cur.fetchone()[0] or 0
        conn.close()
        return int(n)
    except Exception as e:
        print(f"ERROR count_today_tasks_sync: {e}")
        return 0
