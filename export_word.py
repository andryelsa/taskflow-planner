# export_word.py
"""
Модуль экспорта данных в формат Word.
Использует библиотеку python-docx (лабораторная работа #22).
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import List
from models import Task
from datetime import datetime


class WordExporter:
    """Экспортер задач в Word с форматированием"""

    @staticmethod
    def export_to_word(tasks: List[Task], filename: str = "tasks_report.docx"):
        """
        Создаёт Word-документ с отчётом по задачам.
        """
        doc = Document()

        # Заголовок
        title = doc.add_heading('Отчёт по задачам', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Дата формирования
        date_para = doc.add_paragraph()
        date_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        date_run = date_para.add_run(f'Дата формирования: {datetime.now().strftime("%d.%m.%Y %H:%M")}')
        date_run.font.size = Pt(10)
        date_run.font.color.rgb = RGBColor(128, 128, 128)

        # Статистика
        doc.add_heading('Статистика', level=1)
        total = len(tasks)
        completed = sum(1 for t in tasks if t.completed)
        overdue = sum(1 for t in tasks if t.is_overdue())
        active = total - completed - overdue

        stats_para = doc.add_paragraph()
        stats_para.add_run(f'Всего задач: {total}\n')
        stats_para.add_run(f'Выполнено: {completed}\n')
        stats_para.add_run(f'Активно: {active}\n')
        stats_para.add_run(f'Просрочено: {overdue}')

        # Таблица задач
        doc.add_heading('Список задач', level=1)

        if tasks:
            # Создаём таблицу
            table = doc.add_table(rows=1, cols=5)
            table.style = 'Light Grid Accent 1'

            # Заголовки таблицы
            hdr_cells = table.rows[0].cells
            headers = ['ID', 'Название', 'Дедлайн', 'Приоритет', 'Статус']
            for i, header in enumerate(headers):
                hdr_cells[i].text = header
                # Делаем заголовки жирными
                for paragraph in hdr_cells[i].paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True

            # Добавляем данные
            for task in tasks:
                row_cells = table.add_row().cells
                status = "Выполнено" if task.completed else ("Просрочено" if task.is_overdue() else "Активно")

                row_cells[0].text = str(task.id)
                row_cells[1].text = task.title
                row_cells[2].text = task.deadline.strftime("%d.%m.%Y %H:%M")
                row_cells[3].text = task.priority
                row_cells[4].text = status

        # Сохраняем документ
        doc.save(filename)