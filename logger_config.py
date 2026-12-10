# logger_config.py
"""
Настройка системы логирования.
Реализует журналирование событий приложения - лабораторная работа #24.
"""

import logging
import logging.handlers
from datetime import datetime


def setup_logger(name: str = "planner", log_file: str = "planner.log") -> logging.Logger:
    """
    Создаёт и настраивает логгер.
    Логи пишутся в файл и в консоль с разными уровнями детализации.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)  # Минимальный уровень - DEBUG (всё пишем)

    # Формат сообщений: время - имя_логгера - уровень - сообщение
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Обработчик для файла с ротацией (автоматическое создание новых файлов)
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # Максимум 10 МБ на файл
        backupCount=5,  # Храним 5 архивных файлов
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)  # В файл пишем всё
    file_handler.setFormatter(formatter)

    # Обработчик для консоли (только важные сообщения)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)  # В консоль только INFO и выше
    console_handler.setFormatter(formatter)

    # Добавляем обработчики к логгеру (только если ещё не добавлены)
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger


# Создаём глобальный логгер для использования во всём приложении
logger = setup_logger()