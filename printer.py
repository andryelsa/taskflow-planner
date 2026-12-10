# printer.py
"""
Модуль вывода данных на печать.
Генерирует HTML-отчёт и открывает его в браузере с автопечатью (Лаба 23).
"""

import os
import webbrowser
from typing import List
from models import Task
from datetime import datetime


class ReportPrinter:
    """Формирование и вывод отчётов на печать через HTML"""

    @staticmethod
    def print_tasks_report(tasks: List[Task], title: str = "Отчет по задачам"):
        """
        Генерирует HTML-отчёт и открывает его в браузере.
        JavaScript автоматически вызывает диалог печати.
        """
        output_path = "report.html"

        # Генерируем HTML с таблицей и автопечатью
        html_content = ReportPrinter._generate_html(tasks, title)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        # Открываем в браузере — сразу появится диалог печати
        try:
            webbrowser.open(f"file://{os.path.abspath(output_path)}")
            return True
        except Exception as e:
            print(f"Ошибка открытия: {e}")
            return False

    @staticmethod
    def _generate_html(tasks: List[Task], title: str) -> str:
        """Генерация HTML-страницы с отчётом"""
        now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

        # Статистика
        total = len(tasks)
        completed = sum(1 for t in tasks if t.completed)
        overdue = sum(1 for t in tasks if t.is_overdue())
        active = total - completed - overdue

        # Строки таблицы
        rows_html = ""
        if tasks:
            for task in tasks:
                status = "Выполнено" if task.completed else ("Просрочено" if task.is_overdue() else "Активно")
                status_color = "#28a745" if task.completed else ("#dc3545" if task.is_overdue() else "#ffc107")
                rows_html += f"""
                <tr>
                    <td>{task.id}</td>
                    <td>{task.title}</td>
                    <td>{task.deadline.strftime('%d.%m.%Y %H:%M')}</td>
                    <td>{task.priority}</td>
                    <td style="color: {status_color}; font-weight: bold;">{status}</td>
                </tr>"""
        else:
            rows_html = '<tr><td colspan="5" style="text-align: center;">Нет задач</td></tr>'

        html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 40px;
            color: #333;
        }}
        h1 {{
            text-align: center;
            color: #2b6cb0;
            border-bottom: 2px solid #2b6cb0;
            padding-bottom: 10px;
        }}
        .date {{
            text-align: right;
            color: #666;
            font-size: 14px;
            margin-bottom: 30px;
        }}
        .stats {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 30px;
        }}
        .stats p {{
            margin: 5px 0;
            font-size: 16px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        th {{
            background-color: #2b6cb0;
            color: white;
            font-weight: bold;
        }}
        tr:nth-child(even) {{
            background-color: #f2f2f2;
        }}
        .print-btn {{
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 12px 24px;
            background: #28a745;
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            cursor: pointer;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        }}
        .print-btn:hover {{
            background: #218838;
        }}
        @media print {{
            .print-btn {{ display: none; }}
            body {{ margin: 20px; }}
        }}
    </style>
</head>
<body>
    <button class="print-btn" onclick="window.print()">🖨️ Печать</button>

    <h1>{title}</h1>
    <div class="date">Дата формирования: {now}</div>

    <div class="stats">
        <p><strong>Всего задач:</strong> {total}</p>
        <p><strong>Выполнено:</strong> {completed}</p>
        <p><strong>Активно:</strong> {active}</p>
        <p><strong>Просрочено:</strong> {overdue}</p>
    </div>

    <h2>Список задач</h2>
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Название</th>
                <th>Дедлайн</th>
                <th>Приоритет</th>
                <th>Статус</th>
            </tr>
        </thead>
        <tbody>
            {rows_html}
        </tbody>
    </table>

    <script>
        // Автоматически вызываем диалог печати через 500мс после загрузки
        window.onload = function() {{
            setTimeout(function() {{
                window.print();
            }}, 500);
        }};
    </script>
</body>
</html>"""

        return html

    @staticmethod
    def save_report_to_file(tasks: List[Task], filename: str = "report.txt"):
        """Сохранение отчёта в текстовый файл (дополнительно)"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(" ОТЧЕТ ПО ЗАДАЧАМ ".center(80, "=") + "\n")
            f.write(f" Дата: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')} ".center(80) + "\n")
            f.write("=" * 80 + "\n\n")

            for task in tasks:
                status = "✓" if task.completed else ("✗" if task.is_overdue() else "○")
                f.write(f"[{status}] {task.title}\n")
                f.write(f"    ID: {task.id} | Приоритет: {task.priority}\n")
                f.write(f"    Дедлайн: {task.deadline.strftime('%d.%m.%Y %H:%M')}\n")
                if task.description:
                    f.write(f"    Описание: {task.description}\n")
                f.write("\n")