# splash_screen.py
"""Стартовое окно (Splash Screen) с таймером автозакрытия."""

import customtkinter as ctk
from logger_config import logger


class SplashScreen(ctk.CTk):
    """Стартовое окно с таймером автозакрытия (60 сек)"""

    def __init__(self, on_login_callback):
        super().__init__()
        self.title("TaskFlow")
        self.geometry("700x500")
        self.resizable(False, False)

        # Центрирование окна
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"700x500+{(sw - 700) // 2}+{(sh - 500) // 2}")

        self.on_login = on_login_callback
        self.time_left = 60

        ctk.CTkLabel(self, text="TaskFlow", font=ctk.CTkFont(size=36, weight="bold")).pack(pady=30)
        ctk.CTkLabel(self, text="Планировщик задач, дел и событий", font=ctk.CTkFont(size=18)).pack(pady=10)
        ctk.CTkLabel(self, text="Составлена: студент гр. 10701124 Елсаков А.И.\nМинск, БНТУ, ФИТР, 2026 год",
                     font=ctk.CTkFont(size=14)).pack(pady=20)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=30)

        ctk.CTkButton(btn_frame, text="Войти", width=150, height=50, font=ctk.CTkFont(size=16),
                      command=self.on_login_click).pack(side="left", padx=20)
        ctk.CTkButton(btn_frame, text="Выход", width=150, height=50, font=ctk.CTkFont(size=16), fg_color="gray",
                      command=self.on_exit_click).pack(side="left", padx=20)

        self.timer_label = ctk.CTkLabel(self, text=f"Закрытие через {self.time_left} сек.", font=ctk.CTkFont(size=14),
                                        text_color="gray")
        self.timer_label.pack(pady=20)

        self.update_timer()
        logger.info("Splash screen запущен")

    def update_timer(self):
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_label.configure(text=f"Закрытие через {self.time_left} сек.")
            self.after(1000, self.update_timer)
        else:
            self.on_exit_click()

    def on_login_click(self):
        logger.info("Пользователь нажал 'Войти'")
        self.destroy()
        self.on_login()

    def on_exit_click(self):
        logger.info("Выход со стартового экрана")
        self.destroy()