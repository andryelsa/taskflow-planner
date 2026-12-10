# storage.py
"""
Модуль для работы с сохранением и загрузкой данных.
Реализует сериализацию в JSON и XML (лабораторная работа #21).
"""

import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import List
from models import Task
from datetime import datetime


class StorageManager:
    """Менеджер хранилища - статические методы для работы с файлами"""

    @staticmethod
    def save_to_json(tasks: List[Task], filename: str = "tasks.json"):
        """
        Сериализация списка задач в JSON файл.
        JSON - текстовый формат, читаемый человеком, кроссплатформенный.
        """
        # Преобразуем объекты Task в словари через to_dict()
        data = [task.to_dict() for task in tasks]

        # Записываем в файл с красивым форматированием (indent=2)
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @staticmethod
    def load_from_json(filename: str = "tasks.json") -> List[Task]:
        """
        Десериализация из JSON файла обратно в объекты Task.
        Обрабатываем ошибки: файл не найден или повреждён.
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Преобразуем каждый словарь обратно в объект Task
                return [Task.from_dict(item) for item in data]
        except FileNotFoundError:
            return []  # Если файла нет - возвращаем пустой список
        except json.JSONDecodeError:
            return []  # Если файл повреждён - тоже пустой список

    @staticmethod
    def save_to_xml(tasks: List[Task], filename: str = "tasks.xml"):
        """
        Сериализация в XML (альтернативный формат).
        XML более многословный, но тоже кроссплатформенный.
        """
        root = ET.Element("tasks")  # Корневой элемент

        for task in tasks:
            task_elem = ET.SubElement(root, "task")  # Элемент задачи
            # Создаём подэлементы для каждого поля
            ET.SubElement(task_elem, "id").text = str(task.id)
            ET.SubElement(task_elem, "title").text = task.title
            ET.SubElement(task_elem, "description").text = task.description
            ET.SubElement(task_elem, "deadline").text = task.deadline.isoformat()
            ET.SubElement(task_elem, "priority").text = task.priority
            ET.SubElement(task_elem, "completed").text = str(task.completed).lower()
            ET.SubElement(task_elem, "created_at").text = task.created_at.isoformat()

        # Форматируем XML для читаемости
        xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(xml_str)

    @staticmethod
    def load_from_xml(filename: str = "tasks.xml") -> List[Task]:
        """Десериализация из XML файла"""
        try:
            tree = ET.parse(filename)
            root = tree.getroot()
            tasks = []

            for task_elem in root.findall("task"):
                # Извлекаем данные из XML и создаём объект Task
                task = Task(
                    title=task_elem.find("title").text,
                    description=task_elem.find("description").text,
                    deadline=datetime.fromisoformat(task_elem.find("deadline").text),
                    priority=task_elem.find("priority").text,
                    task_id=int(task_elem.find("id").text)
                )
                task.completed = task_elem.find("completed").text == 'true'
                task.created_at = datetime.fromisoformat(task_elem.find("created_at").text)
                tasks.append(task)

            return tasks
        except (FileNotFoundError, ET.ParseError):
            return []