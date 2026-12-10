# localization.py
"""
Модуль локализации приложения.
Реализует поддержку нескольких языков (RU/EN) - лабораторная работа #25.
"""

import json
import os


class Localizer:
    """
    Менеджер локализации - паттерн Singleton.
    Загружает переводы из JSON-файлов и предоставляет доступ по ключам.
    """

    _instance = None
    _current_lang = "ru"  # Язык по умолчанию
    _translations = {}  # Словарь всех переводов

    def __new__(cls):
        """Создаём единственный экземпляр и загружаем переводы"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_translations()
        return cls._instance

    def _load_translations(self):
        """Загружает все файлы переводов из папки i18n/"""
        i18n_dir = "i18n"
        for filename in os.listdir(i18n_dir):
            if filename.endswith('.json'):
                lang = filename.split('.')[0]  # Извлекаем код языка (ru, en)
                with open(os.path.join(i18n_dir, filename), 'r', encoding='utf-8') as f:
                    self._translations[lang] = json.load(f)

    def set_language(self, lang: str):
        """Устанавливает текущий язык приложения"""
        if lang in self._translations:
            self._current_lang = lang

    def get(self, key: str) -> str:
        """
        Получает перевод по ключу.
        Ключ может быть вложенным: "menu.add_task" -> translations["menu"]["add_task"]
        """
        keys = key.split('.')  # Разбиваем ключ по точкам
        value = self._translations.get(self._current_lang, {})

        # Проходим по вложенным словарям
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, key)  # Если ключа нет - возвращаем сам ключ
            else:
                return key

        return value


# Глобальный экземпляр локализатора
localizer = Localizer()