# export_excel.py
"""
Модуль экспорта данных в формат Excel.
Использует библиотеку openpyxl (лабораторная работа #22).
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from typing import List
from models import Task


class ExcelExporter:
    """Экспортер задач в Excel с форматированием"""

    @staticmethod
    def export_to_excel(tasks: List[Task], filename: str = "tasks_report.xlsx"):
        """
        Создаёт Excel-файл с таблицей задач.
        Применяет стили: цвета, границы, автоширину колонок.
        """
        wb = Workbook()  # Создаём новую книгу
        ws = wb.active  # Активный лист
        ws.title = "Задачи"  # Название листа

        # Заголовки таблицы
        headers = ["ID", "Название", "Описание", "Дедлайн", "Приоритет", "Статус", "Создано"]
        ws.append(headers)

        # Стили для заголовков
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_alignment = Alignment(horizontal="center", vertical="center")

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment

        # Добавляем данные задач
        for task in tasks:
            status = "Выполнено" if task.completed else ("Просрочено" if task.is_overdue() else "Активно")
            ws.append([
                task.id,
                task.title,
                task.description,
                task.deadline.strftime("%d.%m.%Y %H:%M"),
                task.priority,
                status,
                task.created_at.strftime("%d.%m.%Y %H:%M")
            ])

        # Автоширина колонок
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # Границы ячеек
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )

        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                cell.border = thin_border

        # Закрепляем первую строку
        ws.freeze_panes = "A2"

        # Сохраняем файл
        wb.save(filename)