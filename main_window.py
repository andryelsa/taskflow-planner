# main_window.py
"""Главное окно приложения TaskFlow с фильтрами и меню Help."""

import customtkinter as ctk
from tkinter import messagebox
import os
from PIL import Image
from models import Task, TaskManager
from storage import StorageManager
from export_excel import ExcelExporter
from export_word import WordExporter
from printer import ReportPrinter
from logger_config import logger
from validators import Validators


class PlannerApp(ctk.CTk):
    """Главное окно приложения"""

    def __init__(self):
        super().__init__()
        self.title("TaskFlow")
        self.geometry("900x700")

        # Ссылки на дочерние окна
        self.help_window = None
        self.about_window = None
        self.add_window = None

        # Индекс выделенной задачи (-1 = ничего не выделено)
        self.selected_index = -1

        self.manager = TaskManager()
        tasks = StorageManager.load_from_json()
        for task in tasks:
            self.manager.add_task(task)

        logger.info("Главное окно запущено")
        self.create_menu()
        self.create_widgets()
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
        self.help_window.title("Справка");
        self.help_window.geometry("600x500")
        self.help_window.resizable(False, False);
        self.help_window.transient(self)
        help_text = ctk.CTkTextbox(self.help_window, wrap="word")
        help_text.pack(fill="both", expand=True, padx=10, pady=10)
        help_text.insert("1.0", """ИНСТРУКЦИЯ ПО ИСПОЛЬЗОВАНИЮ TASKFLOW
========================================

1. ДОБАВЛЕНИЕ ЗАДАЧИ
   - Нажмите 'Добавить задачу', заполните поля.
   - Дедлайн в формате ДД.ММ.ГГГГ ЧЧ:ММ.
   - Приоритет: low, medium, high.

2. УДАЛЕНИЕ ЗАДАЧИ
   - Кликните на задачу в списке, чтобы выделить её.
   - Нажмите кнопку 'Удалить задачу' или клавишу Delete.
   - Подтвердите удаление во всплывающем окне.

3. ФИЛЬТРАЦИЯ ЗАДАЧ
   - Статус: Все / Активные / Выполненные / Просроченные
   - Приоритет: Все / low / medium / high
   - Поиск: вводите текст для поиска по названию
   - Список обновляется мгновенно.

4. ЭКСПОРТ И ПЕЧАТЬ
   - 'Экспорт в Excel' создает tasks_report.xlsx.
   - 'Экспорт в Word' создает tasks_report.docx.
   - 'Печать отчёта' открывает HTML в браузере с автопечатью.

5. ВЫХОД
   - Кнопка 'Выход' внизу справа.
""")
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
        self.about_window.title("О программе");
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
        ctk.CTkLabel(text_frame, text="Планировщик задач, дел и событий\nс поддержкой локализации и экспорта",
                     font=ctk.CTkFont(size=16), wraplength=300).pack(pady=20)
        ctk.CTkLabel(text_frame, text="TaskFlow (version 1.0)", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        ctk.CTkLabel(text_frame, text="Составлена: студент гр. 10701124 Елсаков А.И.", font=ctk.CTkFont(size=14),
                     wraplength=300).pack(pady=10)
        ctk.CTkLabel(text_frame, text="Минск, БНТУ, ФИТР, 2026 год", font=ctk.CTkFont(size=14)).pack(pady=10)
        ctk.CTkButton(text_frame, text="OK", width=100, command=self._on_about_close).pack(pady=30, side="bottom")
        self.about_window.protocol("WM_DELETE_WINDOW", self._on_about_close)
        logger.info("Открыто окно About")

    def _on_about_close(self):
        if self.about_window is not None: self.about_window.destroy(); self.about_window = None

    # ---------- ИНТЕРФЕЙС И ЛОГИКА ----------
    def create_widgets(self):
        ctk.CTkLabel(self, text="TaskFlow", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=10)

        # Кнопки действий
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(pady=10, fill="x", padx=20)

        ctk.CTkButton(button_frame, text="Добавить задачу", command=self.add_task_dialog, fg_color="#2b6cb0").pack(
            side="left", padx=5, pady=5)

        # Кнопка удаления (красная)
        self.delete_btn = ctk.CTkButton(button_frame, text="🗑 Удалить задачу", command=self.delete_selected_task,
                                        fg_color="#dc3545", state="disabled")
        self.delete_btn.pack(side="left", padx=5, pady=5)

        ctk.CTkButton(button_frame, text="Экспорт в Excel", command=self.export_to_excel, fg_color="#d69e2e").pack(
            side="left", padx=5, pady=5)
        ctk.CTkButton(button_frame, text="Экспорт в Word", command=self.export_to_word, fg_color="#c53030").pack(
            side="left", padx=5, pady=5)
        ctk.CTkButton(button_frame, text="Печать отчёта", command=self.print_report, fg_color="#805ad5").pack(
            side="left", padx=5, pady=5)

        # Панель фильтров
        filter_frame = ctk.CTkFrame(self, fg_color="#2b2b2b")
        filter_frame.pack(pady=5, fill="x", padx=20)
        ctk.CTkLabel(filter_frame, text="🔍 Фильтры:", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left",
                                                                                                     padx=10, pady=8)

        ctk.CTkLabel(filter_frame, text="Статус:").pack(side="left", padx=5)
        self.status_var = ctk.StringVar(value="Все")
        self.status_combo = ctk.CTkOptionMenu(filter_frame, values=["Все", "Активные", "Выполненные", "Просроченные"],
                                              variable=self.status_var, width=130,
                                              command=lambda _: self.apply_filters())
        self.status_combo.pack(side="left", padx=5, pady=8)

        ctk.CTkLabel(filter_frame, text="Приоритет:").pack(side="left", padx=5)
        self.priority_var = ctk.StringVar(value="Все")
        self.priority_combo = ctk.CTkOptionMenu(filter_frame, values=["Все", "low", "medium", "high"],
                                                variable=self.priority_var, width=110,
                                                command=lambda _: self.apply_filters())
        self.priority_combo.pack(side="left", padx=5, pady=8)

        ctk.CTkLabel(filter_frame, text="Поиск:").pack(side="left", padx=5)
        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(filter_frame, textvariable=self.search_var,
                                         placeholder_text="Введите название...", width=200)
        self.search_entry.pack(side="left", padx=5, pady=8)
        self.search_var.trace_add("write", lambda *_: self.apply_filters())

        ctk.CTkButton(filter_frame, text="Сбросить", width=90, fg_color="#718096", command=self.reset_filters).pack(
            side="left", padx=10, pady=8)

        self.counter_label = ctk.CTkLabel(filter_frame, text="Всего: 0", font=ctk.CTkFont(size=12),
                                          text_color="#a0aec0")
        self.counter_label.pack(side="right", padx=15, pady=8)

        # Область задач
        self.task_frame = ctk.CTkFrame(self)
        self.task_frame.pack(pady=10, fill="both", expand=True, padx=20)
        ctk.CTkLabel(self.task_frame, text="Список задач:",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        self.task_text = ctk.CTkTextbox(self.task_frame, font=ctk.CTkFont(size=12), wrap="word")
        self.task_text.pack(fill="both", expand=True, padx=10, pady=10)

        # Привязка клика и клавиши Delete
        self.task_text.bind("<Button-1>", self.on_task_click)
        self.task_text.bind("<Delete>", self.on_delete_key)

        # Кнопка "Выход" внизу справа
        exit_frame = ctk.CTkFrame(self, fg_color="transparent")
        exit_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkButton(exit_frame, text="Выход", width=120, height=40, fg_color="gray", command=self.on_exit).pack(
            side="right")

    def on_task_click(self, event):
        """Обработка клика по списку задач - выделение строки"""
        try:
            # Получаем индекс строки, по которой кликнули
            index = self.task_text.index(f"@{event.x},{event.y}")
            line_number = int(index.split('.')[0])

            # Вычисляем индекс задачи (строка 1 = задача 0)
            task_index = line_number - 1

            # Проверяем, что индекс в пределах списка
            filtered = self.get_filtered_tasks()
            if 0 <= task_index < len(filtered):
                self.selected_index = task_index
                self.delete_btn.configure(state="normal")  # Активируем кнопку удаления

                # Визуально выделяем строку (меняем цвет фона)
                self.task_text.tag_configure("selected", background="#2b6cb0", foreground="white")
                self.task_text.tag_remove("selected", "1.0", "end")
                self.task_text.tag_add("selected", f"{line_number}.0", f"{line_number}.end")

                logger.info(f"Выделена задача #{task_index + 1}")
        except Exception:
            pass

    def on_delete_key(self, event):
        """Обработка нажатия клавиши Delete"""
        self.delete_selected_task()
        return "break"  # Предотвращаем стандартное поведение

    def get_filtered_tasks(self):
        """Получение отфильтрованного списка задач"""
        all_tasks = self.manager.get_all_tasks()
        filtered = all_tasks

        status = self.status_var.get()
        if status == "Активные":
            filtered = [t for t in filtered if not t.completed and not t.is_overdue()]
        elif status == "Выполненные":
            filtered = [t for t in filtered if t.completed]
        elif status == "Просроченные":
            filtered = [t for t in filtered if t.is_overdue()]

        priority = self.priority_var.get()
        if priority != "Все":
            filtered = [t for t in filtered if t.priority == priority]

        search_text = self.search_var.get().strip().lower()
        if search_text:
            filtered = [t for t in filtered if search_text in t.title.lower()]

        return filtered

    def delete_selected_task(self):
        """Удаление выделенной задачи"""
        if self.selected_index == -1:
            messagebox.showwarning("Внимание", "Сначала выберите задачу кликом мыши")
            return

        filtered = self.get_filtered_tasks()
        if self.selected_index >= len(filtered):
            return

        task_to_delete = filtered[self.selected_index]

        # Подтверждение удаления
        confirm = messagebox.askyesno(
            "Подтверждение удаления",
            f"Вы действительно хотите удалить задачу?\n\n\"{task_to_delete.title}\""
        )

        if confirm:
            # Удаляем из менеджера
            self.manager.remove_task(task_to_delete.id)
            # Сохраняем изменения
            StorageManager.save_to_json(self.manager.get_all_tasks())

            logger.info(f"Задача удалена: {task_to_delete.title}")
            messagebox.showinfo("Успех", f"Задача \"{task_to_delete.title}\" удалена")

            # Сбрасываем выделение и обновляем список
            self.selected_index = -1
            self.delete_btn.configure(state="disabled")
            self.update_task_list()

    def apply_filters(self):
        """Применение фильтров и обновление списка"""
        self.selected_index = -1
        self.delete_btn.configure(state="disabled")
        self.update_task_list()

    def reset_filters(self):
        """Сброс всех фильтров"""
        self.status_var.set("Все");
        self.priority_var.set("Все");
        self.search_var.set("")
        self.selected_index = -1
        self.delete_btn.configure(state="disabled")
        self.update_task_list();
        logger.info("Фильтры сброшены")

    def update_task_list(self):
        """Обновление списка задач с учётом фильтров"""
        self.task_text.delete("1.0", "end")
        self.task_text.tag_remove("selected", "1.0", "end")

        filtered = self.get_filtered_tasks()
        total_count = len(self.manager.get_all_tasks())

        self.counter_label.configure(text=f"Показано: {len(filtered)} из {total_count}")

        if not filtered:
            self.task_text.insert("1.0",
                                  "Нет задач, соответствующих фильтрам" if total_count > 0 else "Список задач пуст")
            return

        for i, task in enumerate(filtered, 1):
            status_icon = "✓" if task.completed else "○"
            overdue = " [ПРОСРОЧЕНО]" if task.is_overdue() else ""
            line = f"{i}. [{status_icon}] {task.title} (до {task.deadline.strftime('%d.%m.%Y')}) | {task.priority}{overdue}\n"
            self.task_text.insert("end", line)

    def add_task_dialog(self):
        if self.add_window is not None and self.add_window.winfo_exists():
            self.add_window.focus_force();
            self.add_window.lift();
            return
        logger.info("Открыт диалог добавления задачи")
        self.add_window = ctk.CTkToplevel(self)
        self.add_window.title("Добавить задачу");
        self.add_window.geometry("400x380")
        self.add_window.resizable(False, False);
        self.add_window.transient(self)

        ctk.CTkLabel(self.add_window, text="Название:").pack(pady=5);
        title_entry = ctk.CTkEntry(self.add_window, width=300);
        title_entry.pack(pady=5)
        ctk.CTkLabel(self.add_window, text="Описание:").pack(pady=5);
        desc_entry = ctk.CTkEntry(self.add_window, width=300);
        desc_entry.pack(pady=5)
        ctk.CTkLabel(self.add_window, text="Дедлайн (ДД.ММ.ГГГГ ЧЧ:ММ):").pack(pady=5);
        deadline_entry = ctk.CTkEntry(self.add_window, width=300);
        deadline_entry.pack(pady=5)
        ctk.CTkLabel(self.add_window, text="Приоритет (low/medium/high):").pack(pady=5);
        priority_entry = ctk.CTkEntry(self.add_window, width=300);
        priority_entry.pack(pady=5)

        def save_task():
            title = title_entry.get().strip();
            description = desc_entry.get().strip()
            deadline_str = deadline_entry.get().strip();
            priority = priority_entry.get().strip().lower()
            if not title: messagebox.showerror("Ошибка", "Введите название задачи"); return
            is_valid, deadline = Validators.validate_date(deadline_str)
            if not is_valid: messagebox.showerror("Ошибка", "Неверный формат даты"); return
            if not Validators.validate_priority(priority): messagebox.showerror("Ошибка", "Неверный приоритет"); return

            task = Task(title, description, deadline, priority)
            self.manager.add_task(task);
            StorageManager.save_to_json(self.manager.get_all_tasks())
            logger.info(f"Задача создана: {task.title}");
            messagebox.showinfo("Успех", "Задача успешно создана")
            self.add_window.destroy();
            self.add_window = None;
            self.update_task_list()

        ctk.CTkButton(self.add_window, text="Сохранить", command=save_task).pack(pady=20)
        self.add_window.protocol("WM_DELETE_WINDOW", self._on_add_close)

    def _on_add_close(self):
        if self.add_window is not None: self.add_window.destroy(); self.add_window = None

    def export_to_excel(self):
        tasks = self.manager.get_all_tasks()
        if not tasks: messagebox.showwarning("Внимание", "Список задач пуст"); return
        ExcelExporter.export_to_excel(tasks);
        logger.info("Экспорт в Excel выполнен")
        messagebox.showinfo("Успех", "Данные экспортированы в tasks_report.xlsx")

    def export_to_word(self):
        tasks = self.manager.get_all_tasks()
        if not tasks: messagebox.showwarning("Внимание", "Список задач пуст"); return
        WordExporter.export_to_word(tasks);
        logger.info("Экспорт в Word выполнен")
        messagebox.showinfo("Успех", "Данные экспортированы в tasks_report.docx")

    def print_report(self):
        tasks = self.manager.get_all_tasks()
        success = ReportPrinter.print_tasks_report(tasks)
        if success:
            logger.info("HTML-отчёт открыт в браузере с автопечатью")
            messagebox.showinfo("Успех", "Отчёт открыт в браузере!\nДиалог печати появится автоматически.")
        else:
            logger.warning("Не удалось открыть отчёт");
            messagebox.showwarning("Внимание", "Не удалось открыть отчёт")

    def on_exit(self):
        logger.info("Выход из приложения");
        self.destroy()