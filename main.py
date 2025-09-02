import argparse

from chartrack import run_monitor, run_scan
from config import load_config
from db import init_db
from logger import setup_logger


def main() -> None:
    # --- Настройка парсера аргументов ---
    parser = argparse.ArgumentParser(
        description="CharTrack: Утилита для сбора логов текстовых RP из Discord."
    )
    # Код создает подкоманды (scan, monitor), чтобы выбирать режим работы.
    subparsers = parser.add_subparsers(
        dest="command", required=True, help="Доступные режимы"
    )

    # --- Команда 'scan' ---
    parser_scan = subparsers.add_parser(
        "scan", help="Запустить полное сканирование истории сообщений."
    )

    # --- Команда 'monitor' ---
    parser_monitor = subparsers.add_parser(
        "monitor", help="Запустить режим постоянного мониторинга новых сообщений."
    )
    parser_monitor.add_argument(
        "-i",
        "--interval",
        type=int,
        help="Интервал проверки в секундах. Переопределяет значение из config.json.",
    )

    # Код парсит аргументы, переданные при запуске скрипта.
    args = parser.parse_args()

    # --- Загрузка и инициализация ---
    setup_logger()
    config = load_config()
    if not config:
        return

    DISCORD_TOKEN: str = config["DISCORD_TOKEN"]
    CHANNELS_TO_TRACK: dict[str, str] = config["CHANNELS_TO_TRACK"]
    DATABASE_FILE: str = config["DATABASE_FILE"]

    init_db(DATABASE_FILE)

    # --- Выбор режима работы ---
    if args.command == "scan":
        FETCH_CHUNK_SIZE = min(config.get("FETCH_CHUNK_SIZE", 50), 100)
        run_scan(DISCORD_TOKEN, DATABASE_FILE, CHANNELS_TO_TRACK, FETCH_CHUNK_SIZE)

    elif args.command == "monitor":
        # Код использует интервал из ключа --interval, или из конфига, или 60 по умолчанию.
        interval = args.interval or config.get("MONITOR_INTERVAL_SECONDS", 60)
        run_monitor(DISCORD_TOKEN, DATABASE_FILE, CHANNELS_TO_TRACK, interval)


if __name__ == "__main__":
    main()
