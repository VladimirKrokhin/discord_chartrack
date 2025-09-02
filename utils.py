# utils.py (обновленный)

import logging

import requests

logger = logging.getLogger(__name__)

HTTP_OK = 200


def fetch_messages(
    channel_id: str, token: str, limit: int = 100, before_message_id: str | None = None
) -> list[dict] | None:
    """
    Код запрашивает сообщения из указанного канала Discord.
    Может запрашивать сообщения ДО определенного ID.
    """
    logger.debug(f"Запрашиваю {limit} сообщений из канала {channel_id}...")

    # Код формирует базовый URL.
    url = f"https://discord.com/api/v9/channels/{channel_id}/messages?limit={limit}"
    # Код добавляет параметр 'before', если он был передан.
    if before_message_id:
        url += f"&before={before_message_id}"

    headers = {"Authorization": token}

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Код вызовет исключение для статусов 4xx/5xx.

        logger.debug(f"Получен успешный ответ от Discord API для канала {channel_id}.")
        return response.json()

    except requests.RequestException as e:
        logger.error(f"Ошибка при запросе к Discord API для канала {channel_id}: {e}")
        return None
