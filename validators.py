# validators.py
"""
Модуль валидации входных данных.
Использует регулярные выражения для проверки форматов - лабораторная работа #26.
"""

import re
from datetime import datetime
from typing import Tuple, Optional


class Validators:
    """Класс с статическими методами валидации"""

    @staticmethod
    def validate_date(date_str: str) -> Tuple[bool, Optional[datetime]]:
        """
        Проверяет дату в формате ДД.ММ.ГГГГ ЧЧ:ММ.
        Использует регулярное выражение для проверки формата.
        Возвращает кортеж: (валидна ли дата, объект datetime или None)
        """
        # Регулярное выражение: 2 цифры.2 цифры.4 цифры 2 цифры:2 цифры
        pattern = r'^\d{2}\.\d{2}\.\d{4}\s\d{2}:\d{2}$'

        if not re.match(pattern, date_str):
            return False, None  # Формат не совпадает

        try:
            dt = datetime.strptime(date_str, "%d.%m.%Y %H:%M")
            return True, dt  # Формат верный и дата реальная
        except ValueError:
            return False, None  # Формат верный, но дата нереальная (например, 31.02.2023)

    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Проверяет email адрес через регулярное выражение.
        Паттерн: символы@символы.символы (2-4 буквы в домене)
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def validate_priority(priority: str) -> bool:
        """Проверяет, что приоритет одно из допустимых значений"""
        return priority.lower() in ['low', 'medium', 'high']

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Проверяет номер телефона.
        Паттерн: необязательный +, затем цифры, пробелы, дефисы, скобки (10+ символов)
        """
        pattern = r'^\+?[\d\s\-\(\)]{10,}$'
        return bool(re.match(pattern, phone))