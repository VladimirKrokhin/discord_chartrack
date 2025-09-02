import logging

logger = logging.getLogger(__name__)


def parse_messages(messages: list, location_name: str) -> list[tuple]:
    """
    Код преобразует сырые данные от API в структурированный список для записи в БД.
    Использует никнейм пользователя на сервере, если он есть.
    """
    logger.debug(f"Обрабатываю сообщения ({len(messages)} шт.)...")

    logs = []
    for msg in messages:
        # Код пытается получить никнейм из объекта 'member'.
        # Если его нет, используется глобальное имя 'username'.
        character_name = msg.get("member", {}).get("nick") or msg["author"]["username"]

        log_entry = (
            msg["id"],
            msg["timestamp"],
            location_name,
            msg["channel_id"],
            msg["author"]["id"],
            character_name,
            msg["content"],
        )
        logs.append(log_entry)

    return logs
