# main_window.py
"""Главное окно приложения TaskFlow с фильтрами, меню Help и переключением языка."""

import customtkinter as ctk
from tkinter import messagebox
import os
import json
from PIL import Image
from models import Task, TaskManager
from storage import StorageManager
from export_excel import ExcelExporter
from export_word import WordExporter
from printer import ReportPrinter
from logger_config import logger
from localization import localizer
from validators import Validators


class PlannerApp(ctk.CTk):
    """Главное окно приложения"""

    def __init__(self):
        super().__init__()
        self.title(localizer.get("app_title"))
        self.geometry("1100x700")  # Увеличили ширину

        # Ссылки на дочерние окна
        self.help_window = None
        self.about_window = None
        self.add_window = None

        # Индекс выделенной задачи
        self.selected_index = -1

        # Загружаем сохранённый язык из config.json
        self.current_lang = self._load_language()
        localizer.set_language(self.current_lang)

        self.manager = TaskManager()
        tasks = StorageManager.load_from_json()
        for task in tasks:
            self.manager.add_task(task)

        logger.info("Главное окно запущено")
        self.create_menu()
        self.create_widgets()
        self.update_task_list()

    def _load_language(self) -> str:
        try:
            with open("config.json", "r", encoding="utf-8") as f:
                config = json.load(f)
                return config.get("app", {}).get("language", "ru")
        except:
            return "ru"

    def _save_language(self, lang: str):
        try:
            with open("config.json", "r", encoding="utf-8") as f:
                config = json.load(f)
            config["app"]["language"] = lang
            with open("config.json", "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Ошибка сохранения языка: {e}")

    def change_language(self, lang: str):
        """Смена языка с сбросом фильтров"""
        if lang not in ["ru", "en"]:
            return

        self.current_lang = lang
        localizer.set_language(lang)
        self._save_language(lang)

        # СБРАСЫВАЕМ ФИЛЬТРЫ перед обновлением UI
        # Это решает проблему пропажи задач при смене языка
        self.status_var.set(localizer.get("filter.all"))
        self.priority_var.set(localizer.get("filter.all"))
        self.search_var.set("")
        self.selected_index = -1

        # Обновляем значения OptionMenu (иначе они останутся на старом языке)
        self.status_combo.configure(values=[
            localizer.get("filter.all"),
            localizer.get("filter.active"),
            localizer.get("filter.completed"),
            localizer.get("filter.overdue")
        ])
        self.priority_combo.configure(values=[
            localizer.get("filter.all"),
            "low", "medium", "high"
        ])

        # Обновляем весь интерфейс
        self.refresh_ui()

        logger.info(f"Язык изменён на {lang}")
        messagebox.showinfo("Успех", localizer.get("messages.language_changed"))

    def refresh_ui(self):
        """Обновление всех текстовых элементов после смены языка"""
        self.title(localizer.get("app_title"))
        self.title_label.configure(text=localizer.get("app_title"))

        # Кнопки
        self.add_btn.configure(text=localizer.get("menu.add_task"))
        self.delete_btn.configure(text=localizer.get("menu.delete_task"))
        self.export_excel_btn.configure(text=localizer.get("menu.export_excel"))
        self.export_word_btn.configure(text=localizer.get("menu.export_word"))
        self.print_btn.configure(text=localizer.get("menu.print_report"))
        self.lang_btn.configure(text=localizer.get("menu.change_language"))

        # Фильтры
        self.filter_label.configure(text=localizer.get("ui.filters_title"))
        self.status_label.configure(text=localizer.get("ui.status_filter"))
        self.priority_label.configure(text=localizer.get("ui.priority_filter"))
        self.search_label.configure(text=localizer.get("ui.search_filter"))
        self.search_entry.configure(placeholder_text=localizer.get("ui.search_placeholder"))
        self.reset_btn.configure(text=localizer.get("ui.reset_filters"))

        # Заголовок списка и кнопка выхода
        self.task_list_label.configure(text=localizer.get("ui.task_list_title"))
        self.exit_btn.configure(text=localizer.get("menu.exit"))

        # Обновляем список задач
        self.update_task_list()

    # ---------- МЕНЮ HELP ----------
    def create_menu(self):
        menu_bar = ctk.CTkFrame(self, height=30, fg_color="transparent")
        menu_bar.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(menu_bar, text="Help", width=80, height=30, command=self.show_help_menu, fg_color="#2b6cb0").pack(
            side="left", padx=5)

    def show_help_menu(self):
        choice = messagebox.askquestion("Help", "Выберите раздел:\n\n'Yes' - Справка\n'No' - About", icon='question')
        if choice == 'yes':
            self.show_help()
        else:
            self.show_about()

    def show_help(self):
        if self.help_window is not None and self.help_window.winfo_exists():
            self.help_window.focus_force();
            self.help_window.lift();
            return
        self.help_window = ctk.CTkToplevel(self)
        self.help_window.title(localizer.get("help.title"));
        self.help_window.geometry("600x500")
        self.help_window.resizable(False, False);
        self.help_window.transient(self)
        help_text = ctk.CTkTextbox(self.help_window, wrap="word")
        help_text.pack(fill="both", expand=True, padx=10, pady=10)
        help_text.insert("1.0", localizer.get("help.content"))
        help_text.configure(state="disabled")
        self.help_window.protocol("WM_DELETE_WINDOW", self._on_help_close)
        logger.info("Открыта справка")

    def _on_help_close(self):
        if self.help_window is not None: self.help_window.destroy(); self.help_window = None

    def show_about(self):
        if self.about_window is not None and self.about_window.winfo_exists():
            self.about_window.focus_force();
            self.about_window.lift();
            return
        self.about_window = ctk.CTkToplevel(self)
        self.about_window.title(localizer.get("about.title"));
        self.about_window.geometry("700x500")
        self.about_window.resizable(False, False);
        self.about_window.transient(self)

        photo_frame = ctk.CTkFrame(self.about_window, width=300, height=400)
        photo_frame.pack(side="left", padx=20, pady=20, fill="y");
        photo_frame.pack_propagate(False)

        photo_path = os.path.join(os.path.dirname(__file__), "about_photo.jpg")
        if os.path.exists(photo_path):
            try:
                pil_image = Image.open(photo_path).resize((280, 380), Image.Resampling.LANCZOS)
                ctk.CTkLabel(photo_frame, image=ctk.CTkImage(pil_image, size=(280, 380)), text="").pack(expand=True)
            except Exception as e:
                logger.error(f"Ошибка загрузки фото: {e}");
                ctk.CTkLabel(photo_frame, text="Ошибка фото").pack(expand=True)
        else:
            ctk.CTkLabel(photo_frame, text="Фото не найдено\n(about_photo.jpg)").pack(expand=True)

        text_frame = ctk.CTkFrame(self.about_window)
        text_frame.pack(side="right", padx=20, pady=20, fill="both", expand=True)
        ctk.CTkLabel(text_frame, text=localizer.get("about.description"), font=ctk.CTkFont(size=16),
                     wraplength=300).pack(pady=20)
        ctk.CTkLabel(text_frame, text=localizer.get("about.version"), font=ctk.CTkFont(size=18, weight="bold")).pack(
            pady=10)
        ctk.CTkLabel(text_frame, text=localizer.get("about.author"), font=ctk.CTkFont(size=14), wraplength=300).pack(
            pady=10)
        ctk.CTkLabel(text_frame, text=localizer.get("about.year"), font=ctk.CTkFont(size=14)).pack(pady=10)
        ctk.CTkButton(text_frame, text="OK", width=100, command=self._on_about_close).pack(pady=30, side="bottom")
        self.about_window.protocol("WM_DELETE_WINDOW", self._on_about_close)
        logger.info("Открыто окно About")

    def _on_about_close(self):
        if self.about_window is not None: self.about_window.destroy(); self.about_window = None

    # ---------- ИНТЕРФЕЙС И ЛОГИКА ----------
    def create_widgets(self):
        self.title_label = ctk.CTkLabel(self, text=localizer.get("app_title"), font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=10)

        # ===== РЯД 1: Основные действия =====
        button_frame1 = ctk.CTkFrame(self)
        button_frame1.pack(pady=5, fill="x", padx=20)

        self.add_btn = ctk.CTkButton(button_frame1, text=localizer.get("menu.add_task"), command=self.add_task_dialog,
                                     fg_color="#2b6cb0")
        self.add_btn.pack(side="left", padx=5, pady=5)

        self.delete_btn = ctk.CTkButton(button_frame1, text=localizer.get("menu.delete_task"),
                                        command=self.delete_selected_task, fg_color="#dc3545", state="disabled")
        self.delete_btn.pack(side="left", padx=5, pady=5)

        self.export_excel_btn = ctk.CTkButton(button_frame1, text=localizer.get("menu.export_excel"),
                                              command=self.export_to_excel, fg_color="#d69e2e")
        self.export_excel_btn.pack(side="left", padx=5, pady=5)

        # ===== РЯД 2: Экспорт, печать, язык =====
        button_frame2 = ctk.CTkFrame(self)
        button_frame2.pack(pady=5, fill="x", padx=20)

        self.export_word_btn = ctk.CTkButton(button_frame2, text=localizer.get("menu.export_word"),
                                             command=self.export_to_word, fg_color="#c53030")
        self.export_word_btn.pack(side="left", padx=5, pady=5)

        self.print_btn = ctk.CTkButton(button_frame2, text=localizer.get("menu.print_report"),
                                       command=self.print_report, fg_color="#805ad5")
        self.print_btn.pack(side="left", padx=5, pady=5)

        self.lang_btn = ctk.CTkButton(button_frame2, text=localizer.get("menu.change_language"),
                                      command=self._show_language_dialog, fg_color="#2d8659")
        self.lang_btn.pack(side="left", padx=5, pady=5)

        # ===== ПАНЕЛЬ ФИЛЬТРОВ =====
        filter_frame = ctk.CTkFrame(self, fg_color="#2b2b2b")
        filter_frame.pack(pady=5, fill="x", padx=20)

        self.filter_label = ctk.CTkLabel(filter_frame, text=localizer.get("ui.filters_title"),
                                         font=ctk.CTkFont(size=14, weight="bold"))
        self.filter_label.pack(side="left", padx=10, pady=8)

        self.status_label = ctk.CTkLabel(filter_frame, text=localizer.get("ui.status_filter"))
        self.status_label.pack(side="left", padx=5)
        self.status_var = ctk.StringVar(value=localizer.get("filter.all"))
        self.status_combo = ctk.CTkOptionMenu(filter_frame, values=[
            localizer.get("filter.all"),
            localizer.get("filter.active"),
            localizer.get("filter.completed"),
            localizer.get("filter.overdue")
        ], variable=self.status_var, width=130, command=lambda _: self.apply_filters())
        self.status_combo.pack(side="left", padx=5, pady=8)

        self.priority_label = ctk.CTkLabel(filter_frame, text=localizer.get("ui.priority_filter"))
        self.priority_label.pack(side="left", padx=5)
        self.priority_var = ctk.StringVar(value=localizer.get("filter.all"))
        self.priority_combo = ctk.CTkOptionMenu(filter_frame, values=[
            localizer.get("filter.all"),
            "low", "medium", "high"
        ], variable=self.priority_var, width=110, command=lambda _: self.apply_filters())
        self.priority_combo.pack(side="left", padx=5, pady=8)

        self.search_label = ctk.CTkLabel(filter_frame, text=localizer.get("ui.search_filter"))
        self.search_label.pack(side="left", padx=5)
        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(filter_frame, textvariable=self.search_var,
                                         placeholder_text=localizer.get("ui.search_placeholder"), width=200)
        self.search_entry.pack(side="left", padx=5, pady=8)
        self.search_var.trace_add("write", lambda *_: self.apply_filters())

        self.reset_btn = ctk.CTkButton(filter_frame, text=localizer.get("ui.reset_filters"), width=90,
                                       fg_color="#718096", command=self.reset_filters)
        self.reset_btn.pack(side="left", padx=10, pady=8)

        self.counter_label = ctk.CTkLabel(filter_frame, text="Всего: 0", font=ctk.CTkFont(size=12),
                                          text_color="#a0aec0")
        self.counter_label.pack(side="right", padx=15, pady=8)

        # ===== ОБЛАСТЬ ЗАДАЧ =====
        self.task_frame = ctk.CTkFrame(self)
        self.task_frame.pack(pady=10, fill="both", expand=True, padx=20)
        self.task_list_label = ctk.CTkLabel(self.task_frame, text=localizer.get("ui.task_list_title"),
                                            font=ctk.CTkFont(size=14, weight="bold"))
        self.task_list_label.pack(pady=10)
        self.task_text = ctk.CTkTextbox(self.task_frame, font=ctk.CTkFont(size=12), wrap="word")
        self.task_text.pack(fill="both", expand=True, padx=10, pady=10)

        self.task_text.bind("<Button-1>", self.on_task_click)
        self.task_text.bind("<Delete>", self.on_delete_key)

        # Кнопка "Выход"
        exit_frame = ctk.CTkFrame(self, fg_color="transparent")
        exit_frame.pack(fill="x", padx=20, pady=10)
        self.exit_btn = ctk.CTkButton(exit_frame, text=localizer.get("menu.exit"), width=120, height=40,
                                      fg_color="gray", command=self.on_exit)
        self.exit_btn.pack(side="right")

    def _show_language_dialog(self):
        lang = messagebox.askquestion(
            localizer.get("menu.change_language"),
            f"{localizer.get('lang.select_prompt')}\n\n'Yes' - English\n'No' - Русский",
            icon='question'
        )
        if lang == 'yes':
            self.change_language("en")
        else:
            self.change_language("ru")

    def on_task_click(self, event):
        try:
            index = self.task_text.index(f"@{event.x},{event.y}")
            line_number = int(index.split('.')[0])
            task_index = line_number - 1
            filtered = self.get_filtered_tasks()
            if 0 <= task_index < len(filtered):
                self.selected_index = task_index
                self.delete_btn.configure(state="normal")
                self.task_text.tag_configure("selected", background="#2b6cb0", foreground="white")
                self.task_text.tag_remove("selected", "1.0", "end")
                self.task_text.tag_add("selected", f"{line_number}.0", f"{line_number}.end")
        except Exception:
            pass

    def on_delete_key(self, event):
        self.delete_selected_task()
        return "break"

    def get_filtered_tasks(self):
        all_tasks = self.manager.get_all_tasks()
        filtered = all_tasks

        status = self.status_var.get()
        if status == localizer.get("filter.active"):
            filtered = [t for t in filtered if not t.completed and not t.is_overdue()]
        elif status == localizer.get("filter.completed"):
            filtered = [t for t in filtered if t.completed]
        elif status == localizer.get("filter.overdue"):
            filtered = [t for t in filtered if t.is_overdue()]

        priority = self.priority_var.get()
        if priority != localizer.get("filter.all"):
            filtered = [t for t in filtered if t.priority == priority]

        search_text = self.search_var.get().strip().lower()
        if search_text:
            filtered = [t for t in filtered if search_text in t.title.lower()]

        return filtered

    def delete_selected_task(self):
        if self.selected_index == -1:
            messagebox.showwarning(localizer.get("dialog.warning"), localizer.get("dialog.select_task_first"))
            return

        filtered = self.get_filtered_tasks()
        if self.selected_index >= len(filtered):
            return

        task_to_delete = filtered[self.selected_index]
        confirm = messagebox.askyesno(
            localizer.get("dialog.confirm_delete"),
            f"{localizer.get('dialog.delete_confirm_text')}\n\n\"{task_to_delete.title}\""
        )

        if confirm:
            self.manager.remove_task(task_to_delete.id)
            StorageManager.save_to_json(self.manager.get_all_tasks())
            logger.info(f"Задача удалена: {task_to_delete.title}")
            messagebox.showinfo(localizer.get("dialog.success"),
                                f"{localizer.get('dialog.task_deleted')} \"{task_to_delete.title}\"")
            self.selected_index = -1
            self.delete_btn.configure(state="disabled")
            self.update_task_list()

    def apply_filters(self):
        self.selected_index = -1
        self.delete_btn.configure(state="disabled")
        self.update_task_list()

    def reset_filters(self):
        self.status_var.set(localizer.get("filter.all"))
        self.priority_var.set(localizer.get("filter.all"))
        self.search_var.set("")
        self.selected_index = -1
        self.delete_btn.configure(state="disabled")
        self.update_task_list()
        logger.info("Фильтры сброшены")

    def update_task_list(self):
        self.task_text.delete("1.0", "end")
        self.task_text.tag_remove("selected", "1.0", "end")

        filtered = self.get_filtered_tasks()
        total_count = len(self.manager.get_all_tasks())

        self.counter_label.configure(
            text=f"{localizer.get('ui.shown')}: {len(filtered)} {localizer.get('ui.of')} {total_count}")

        if not filtered:
            if total_count == 0:
                self.task_text.insert("1.0", localizer.get("ui.task_list_empty"))
            else:
                self.task_text.insert("1.0", localizer.get("ui.no_tasks_match"))
            return

        for i, task in enumerate(filtered, 1):
            status_icon = "✓" if task.completed else "○"
            overdue = f" [{localizer.get('task.overdue')}]" if task.is_overdue() else ""
            line = f"{i}. [{status_icon}] {task.title} ({localizer.get('task.until')} {task.deadline.strftime('%d.%m.%Y')}) | {task.priority}{overdue}\n"
            self.task_text.insert("end", line)

    def add_task_dialog(self):
        if self.add_window is not None and self.add_window.winfo_exists():
            self.add_window.focus_force();
            self.add_window.lift();
            return
        logger.info("Открыт диалог добавления задачи")
        self.add_window = ctk.CTkToplevel(self)
        self.add_window.title(localizer.get("dialog.add_task"));
        self.add_window.geometry("400x380")
        self.add_window.resizable(False, False);
        self.add_window.transient(self)

        ctk.CTkLabel(self.add_window, text=localizer.get("task.title") + ":").pack(pady=5);
        title_entry = ctk.CTkEntry(self.add_window, width=300);
        title_entry.pack(pady=5)
        ctk.CTkLabel(self.add_window, text=localizer.get("task.description") + ":").pack(pady=5);
        desc_entry = ctk.CTkEntry(self.add_window, width=300);
        desc_entry.pack(pady=5)
        ctk.CTkLabel(self.add_window, text=localizer.get("task.deadline") + ":").pack(pady=5);
        deadline_entry = ctk.CTkEntry(self.add_window, width=300);
        deadline_entry.pack(pady=5)
        ctk.CTkLabel(self.add_window, text=localizer.get("task.priority") + ":").pack(pady=5);
        priority_entry = ctk.CTkEntry(self.add_window, width=300);
        priority_entry.pack(pady=5)

        def save_task():
            title = title_entry.get().strip();
            description = desc_entry.get().strip()
            deadline_str = deadline_entry.get().strip();
            priority = priority_entry.get().strip().lower()
            if not title: messagebox.showerror(localizer.get("dialog.error"),
                                               localizer.get("validation.title_required")); return
            is_valid, deadline = Validators.validate_date(deadline_str)
            if not is_valid: messagebox.showerror(localizer.get("dialog.error"),
                                                  localizer.get("validation.invalid_date")); return
            if not Validators.validate_priority(priority): messagebox.showerror(localizer.get("dialog.error"),
                                                                                localizer.get(
                                                                                    "validation.invalid_priority")); return

            task = Task(title, description, deadline, priority)
            self.manager.add_task(task);
            StorageManager.save_to_json(self.manager.get_all_tasks())
            logger.info(f"Задача создана: {task.title}");
            messagebox.showinfo(localizer.get("dialog.success"), localizer.get("dialog.task_created"))
            self.add_window.destroy();
            self.add_window = None;
            self.update_task_list()

        ctk.CTkButton(self.add_window, text=localizer.get("button.save"), command=save_task).pack(pady=20)
        self.add_window.protocol("WM_DELETE_WINDOW", self._on_add_close)

    def _on_add_close(self):
        if self.add_window is not None: self.add_window.destroy(); self.add_window = None

    def export_to_excel(self):
        tasks = self.manager.get_all_tasks()
        if not tasks: messagebox.showwarning(localizer.get("dialog.warning"),
                                             localizer.get("dialog.task_list_empty")); return
        ExcelExporter.export_to_excel(tasks);
        logger.info("Экспорт в Excel выполнен")
        messagebox.showinfo(localizer.get("dialog.success"), localizer.get("dialog.export_excel_success"))

    def export_to_word(self):
        tasks = self.manager.get_all_tasks()
        if not tasks: messagebox.showwarning(localizer.get("dialog.warning"),
                                             localizer.get("dialog.task_list_empty")); return
        WordExporter.export_to_word(tasks);
        logger.info("Экспорт в Word выполнен")
        messagebox.showinfo(localizer.get("dialog.success"), localizer.get("dialog.export_word_success"))

    def print_report(self):
        tasks = self.manager.get_all_tasks()
        success = ReportPrinter.print_tasks_report(tasks)
        if success:
            logger.info("HTML-отчёт открыт в браузере с автопечатью")
            messagebox.showinfo(localizer.get("dialog.success"), localizer.get("dialog.print_success"))
        else:
            logger.warning("Не удалось открыть отчёт");
            messagebox.showwarning(localizer.get("dialog.warning"), localizer.get("dialog.print_error"))

    def on_exit(self):
        logger.info("Выход из приложения");
        self.destroy()