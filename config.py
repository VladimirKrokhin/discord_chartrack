import json
import logging
import os

logger = logging.getLogger(__name__)


def load_config() -> None:
    """
    Код загружает конфигурацию из файла config.json.
    """
    logger.debug("Загружаю конфигурацию...")
    config_path = "config.json"

    if not os.path.exists(config_path):
        logger.critical(
            f"Файл конфигурации '{config_path}' не найден. Приложение не может продолжить работу."
        )
        raise


    try:
        with open("config.json", "r", encoding="utf-8") as f:
            result = json.load(f)
    except Exception as exc:
        logger.critical(f"Ошибка при загрузке конфигурации: {exc}.")
        raise

    logger.debug("Конфигурация успешно загружена...")

    return result
