# Базовый образ: лёгкий Python 3.12
FROM python:3.12-slim

# Метаданные
LABEL maintainer="Elsakov A."
LABEL description="TaskFlow - курсовой проект КПО"

# Рабочая директория внутри контейнера
WORKDIR /app

# Сначала копируем зависимости и устанавливаем их
# (это создаёт кэшируемый слой Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь код приложения
COPY main.py splash_screen.py main_window.py models.py storage.py \
     export_excel.py export_word.py printer.py \
     logger_config.py localization.py validators.py config.json ./

# Копируем папки с ресурсами и тестами
COPY i18n/ ./i18n/
COPY tests/ ./tests/

# Переменные окружения (можно менять при запуске)
ENV APP_LANGUAGE=ru \
    APP_LOG_LEVEL=INFO \
    PYTHONUNBUFFERED=1

# По умолчанию запускаем тесты (они работают без GUI)
CMD ["python", "-m", "pytest", "tests/", "-v"]