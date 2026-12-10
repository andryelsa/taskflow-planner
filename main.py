# main.py
"""Точка входа в приложение TaskFlow. Запускает стартовый экран."""

import sys
import os

# Добавляем корень проекта в пути, чтобы импорты работали корректно
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from logger_config import logger
from splash_screen import SplashScreen
from main_window import PlannerApp


def main():
    """Главная функция запуска приложения"""
    logger.info("Запуск приложения TaskFlow")

    def on_login():
        """Коллбэк перехода из Splash в главное окно"""
        app = PlannerApp()
        app.mainloop()

    splash = SplashScreen(on_login_callback=on_login)
    splash.mainloop()


if __name__ == "__main__":
    main()