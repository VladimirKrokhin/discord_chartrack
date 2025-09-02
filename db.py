import logging
import sqlite3

logger = logging.getLogger(__name__)


def init_db(db_name: str) -> None:
    """
    Код создает базу данных SQLite и таблицу для логов, если их еще нет.
    """
    logger.debug(f'Создаю базу данных SQLite "{db_name}".')
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS logs (
        message_id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        location TEXT NOT NULL,
        channel_id TEXT NOT NULL,
        author_id TEXT NOT NULL,
        character_name TEXT NOT NULL,
        message TEXT
    )
    """
    )

    conn.commit()
    conn.close()
    logger.info(f"База данных '{db_name}' готова к работе.")


def get_existing_message_ids(db_name: str, message_ids: list[str]) -> set[str]:
    """
    Код проверяет список ID сообщений и возвращает те, что уже есть в базе.
    """
    if not message_ids:
        return set()

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    placeholders = ",".join("?" for _ in message_ids)
    query = f"SELECT message_id FROM logs WHERE message_id IN ({placeholders})"

    cursor.execute(query, message_ids)

    existing_ids = {row[0] for row in cursor.fetchall()}

    conn.close()
    return existing_ids


def save_logs_to_db(db_name: str, logs: list) -> None:
    """
    Код сохраняет список структурированных логов в базу данных SQLite.
    """
    logger.debug(f'Сохраняю логи в базу данных "{db_name}" (логов: {len(logs)}).')
    if not logs:
        logger.warning("Нет логов, сохранение не выполнено.")
        return

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    initial_changes = conn.total_changes

    cursor.executemany(
        """
    INSERT OR IGNORE INTO logs (message_id, timestamp, location, channel_id, author_id, character_name, message)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        logs,
    )

    # Код возвращает количество реально добавленных (новых) строк.
    last_total_changes = conn.total_changes
    changed_rows_count = last_total_changes - initial_changes
    logger.info(f"Логи сохранены в базе данных. Затронуто {changed_rows_count} строк.")

    conn.commit()
    conn.close()

    return
