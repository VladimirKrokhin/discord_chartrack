import json
import logging.config
import sys


def setup_logger(config_path="logger.json"):
    """
    Настраивает глобальный логгер, используя JSON-файл.
    """
    try:
        # Получаем корневой логгер и очищаем его обработчики
        root_logger = logging.getLogger()
        # if root_logger.hasHandlers():
        #     root_logger.handlers.clear()

        with open(config_path, "r") as f:
            config = json.load(f)
            logging.config.dictConfig(config)

    except FileNotFoundError:
        print(
            f"Ошибка: Файл конфигурации логгера '{config_path}' не найден.",
            file=sys.stderr,
        )
        # Если файл не найден, используем базовую конфигурацию, чтобы приложение не упало.
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(module)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    except Exception as e:
        print(f"Ошибка при загрузке конфигурации логгера: {e}", file=sys.stderr)
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(module)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
