# tests/test_tasks.py
"""
Unit-тесты для проверки бизнес-логики приложения.
Реализует методологию TDD (Test Driven Development) - лабораторная работа #28.
"""

import unittest
from datetime import datetime, timedelta
from models import Task, PriorityTask, TaskManager
from validators import Validators
from storage import StorageManager
import os


class TestTask(unittest.TestCase):
    """Тесты для класса Task"""

    def setUp(self):
        """Выполняется перед каждым тестом - создаёт тестовые данные"""
        self.task = Task(
            title="Test Task",
            description="Test Description",
            deadline=datetime.now() + timedelta(days=1),
            priority="medium"
        )

    def test_task_creation(self):
        """Тест: задача создаётся с правильными полями"""
        self.assertEqual(self.task.title, "Test Task")
        self.assertEqual(self.task.priority, "medium")
        self.assertFalse(self.task.completed)

    def test_mark_completed(self):
        """Тест: отметка задачи как выполненной"""
        self.task.mark_completed()
        self.assertTrue(self.task.completed)

    def test_is_overdue(self):
        """Тест: проверка просроченной задачи"""
        # Создаём просроченную задачу
        overdue_task = Task(
            title="Overdue",
            description="Test",
            deadline=datetime.now() - timedelta(days=1)
        )
        self.assertTrue(overdue_task.is_overdue())

        # Создаём задачу в будущем
        future_task = Task(
            title="Future",
            description="Test",
            deadline=datetime.now() + timedelta(days=1)
        )
        self.assertFalse(future_task.is_overdue())

    def test_serialization(self):
        """Тест: сериализация и десериализация задачи"""
        task_dict = self.task.to_dict()
        restored_task = Task.from_dict(task_dict)

        self.assertEqual(self.task.id, restored_task.id)
        self.assertEqual(self.task.title, restored_task.title)
        self.assertEqual(self.task.priority, restored_task.priority)


class TestValidators(unittest.TestCase):
    """Тесты для валидаторов"""

    def test_validate_date_valid(self):
        """Тест: валидная дата проходит проверку"""
        is_valid, dt = Validators.validate_date("15.12.2026 14:30")
        self.assertTrue(is_valid)
        self.assertIsNotNone(dt)

    def test_validate_date_invalid(self):
        """Тест: невалидная дата отклоняется"""
        is_valid, dt = Validators.validate_date("invalid")
        self.assertFalse(is_valid)
        self.assertIsNone(dt)

    def test_validate_email(self):
        """Тест: проверка email адресов"""
        self.assertTrue(Validators.validate_email("test@example.com"))
        self.assertFalse(Validators.validate_email("invalid-email"))


class TestStorage(unittest.TestCase):
    """Тесты для работы с хранилищем"""

    def setUp(self):
        """Создаём тестовый файл"""
        self.test_file = "test_tasks.json"

    def tearDown(self):
        """Удаляем тестовый файл после каждого теста"""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_save_and_load_json(self):
        """Тест: сохранение и загрузка JSON"""
        tasks = [
            Task("Task 1", "Desc 1", datetime.now()),
            Task("Task 2", "Desc 2", datetime.now() + timedelta(days=1))
        ]

        StorageManager.save_to_json(tasks, self.test_file)
        loaded_tasks = StorageManager.load_from_json(self.test_file)

        self.assertEqual(len(loaded_tasks), 2)
        self.assertEqual(loaded_tasks[0].title, "Task 1")


if __name__ == '__main__':
    unittest.main()