# chartrack.py (обновленный)

import logging
import time
from parser import parse_messages

from db import get_existing_message_ids, save_logs_to_db
from utils import fetch_messages

logger = logging.getLogger(__name__)


def run_scan(
    discord_token: str,
    database_file: str,
    channels_to_track: dict[str, str],
    chunk_size: int,
) -> None:
    """
    Код выполняет полное сканирование каналов до первого найденного старого сообщения.
    """
    logger.warning(
        "ВНИМАНИЕ: Автоматизация аккаунта пользователя нарушает ToS Discord и может привести к блокировке."
    )
    logger.info("Запущен режим полного сканирования истории...")

    for location, channel_id in channels_to_track.items():
        logger.info(f'Сканирую локацию: "{location}" (ID: {channel_id})')
        all_new_messages_for_channel = []
        last_message_id = None

        while True:
            messages_chunk = fetch_messages(
                channel_id, discord_token, chunk_size, before_message_id=last_message_id
            )
            if not messages_chunk:
                logger.info(
                    f'В локации "{location}" больше нет сообщений для загрузки.'
                )
                break

            last_message_id = messages_chunk[-1]["id"]
            chunk_ids = [msg["id"] for msg in messages_chunk]
            existing_ids = get_existing_message_ids(database_file, chunk_ids)
            new_messages = [
                msg for msg in messages_chunk if msg["id"] not in existing_ids
            ]
            all_new_messages_for_channel.extend(new_messages)

            if existing_ids:
                logger.info(
                    f'В локации "{location}" обнаружены ранее сохраненные сообщения. Сканирование завершено.'
                )
                break

        if all_new_messages_for_channel:
            chronological_messages = list(reversed(all_new_messages_for_channel))
            logs = parse_messages(chronological_messages, location)
            save_logs_to_db(database_file, logs)
        else:
            logger.info(f'В локации "{location}" новых сообщений не найдено.')

    logger.info(f"Полное сканирование завершено.")


def run_monitor(
    discord_token: str,
    database_file: str,
    channels_to_track: dict[str, str],
    interval: int,
) -> None:
    """
    Код запускает режим постоянного мониторинга, проверяя наличие новых сообщений
    каждые N секунд.
    """
    logger.warning(
        "ВНИМАНИЕ: Автоматизация аккаунта пользователя нарушает ToS Discord и может привести к блокировке."
    )
    logger.info(
        f"Запущен режим мониторинга. Проверка каждые {interval} секунд. (Для остановки нажмите Ctrl+C)"
    )

    while True:
        try:
            logger.info("Начинаю цикл проверки новых сообщений...")

            for location, channel_id in channels_to_track.items():
                # В режиме мониторинга запрашиваем только небольшое количество последних сообщений.
                messages = fetch_messages(channel_id, discord_token, limit=20)

                if messages:
                    # Код проверяет, какие из полученных сообщений уже есть в нашей базе.
                    message_ids = [msg["id"] for msg in messages]
                    existing_ids = get_existing_message_ids(database_file, message_ids)

                    # Код оставляет только те сообщения, которых еще нет в базе.
                    new_messages = [
                        msg for msg in messages if msg["id"] not in existing_ids
                    ]

                    if new_messages:
                        logger.info(
                            f'В локации "{location}" найдено {len(new_messages)} новых сообщений.'
                        )
                        # Код переворачивает список для правильного хронологического порядка.
                        chronological_messages = list(reversed(new_messages))
                        logs = parse_messages(chronological_messages, location)
                        save_logs_to_db(database_file, logs)

            logger.info(f"Цикл проверки завершен.")
            logger.info(f"Следующая проверка через {interval} секунд...")
            time.sleep(interval)

        except KeyboardInterrupt:
            logger.info(
                "Получен сигнал прерывания (Ctrl+C). Завершаю режим мониторинга."
            )
            break
        except Exception as e:
            logger.error(
                f"В цикле мониторинга произошла ошибка: {e}. Попробую снова через {interval} секунд."
            )
            time.sleep(interval)
