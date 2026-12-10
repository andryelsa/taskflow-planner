# models.py
"""
Модели данных приложения.
Здесь реализованы принципы ООП: инкапсуляция, наследование, полиморфизм.
"""

from datetime import datetime
from typing import Optional


class Task:
    """
    Базовый класс задачи.
    Инкапсуляция: данные скрыты, доступ через методы.
    """

    def __init__(self, title: str, description: str, deadline: datetime,
                 priority: str = "medium", task_id: Optional[int] = None):
        """Конструктор - инициализация полей объекта"""
        self.id = task_id or self._generate_id()  # Если ID не передан - генерируем
        self.title = title
        self.description = description
        self.deadline = deadline
        self.priority = priority
        self.completed = False  # По умолчанию задача не выполнена
        self.created_at = datetime.now()  # Время создания

    def _generate_id(self) -> int:
        """Приватный метод генерации ID (инкапсуляция)"""
        return int(datetime.now().timestamp() * 1000) % 1000000

    def mark_completed(self):
        """Метод изменения состояния (инкапсуляция)"""
        self.completed = True

    def is_overdue(self) -> bool:
        """Проверка просрочки (бизнес-логика)"""
        return datetime.now() > self.deadline and not self.completed

    def to_dict(self) -> dict:
        """Сериализация объекта в словарь (для JSON - лаба 21)"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'deadline': self.deadline.isoformat(),  # datetime -> строка
            'priority': self.priority,
            'completed': self.completed,
            'created_at': self.created_at.isoformat()
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        """Десериализация из словаря (обратный процесс)"""
        task = cls(
            title=data['title'],
            description=data['description'],
            deadline=datetime.fromisoformat(data['deadline']),  # строка -> datetime
            priority=data.get('priority', 'medium'),
            task_id=data.get('id')
        )
        task.completed = data.get('completed', False)
        task.created_at = datetime.fromisoformat(data.get('created_at', datetime.now().isoformat()))
        return task

    def __str__(self) -> str:
        """Полиморфизм: строковое представление объекта"""
        status = "✓" if self.completed else "○"
        overdue = " [ПРОСРОЧЕНО]" if self.is_overdue() else ""
        return f"[{self.id}] {status} {self.title} (до {self.deadline.strftime('%d.%m.%Y')}){overdue}"


class PriorityTask(Task):
    """
    Наследник класса Task (наследование - принцип ООП).
    Добавляет функционал для высокоприоритетных задач.
    """

    def __init__(self, title: str, description: str, deadline: datetime,
                 reminder_hours: int = 24, **kwargs):
        """Вызываем конструктор родителя через super()"""
        super().__init__(title, description, deadline, priority="high", **kwargs)
        self.reminder_hours = reminder_hours  # Дополнительное поле

    def should_remind(self) -> bool:
        """Новый метод для напоминаний (расширение функционала родителя)"""
        time_left = self.deadline - datetime.now()
        return time_left.total_seconds() <= self.reminder_hours * 3600 and not self.completed


class TaskManager:
    """
    Менеджер задач - паттерн Singleton (одиночка).
    Гарантирует, что во всём приложении только один экземпляр менеджера.
    """
    _instance = None  # Храним единственный экземпляр

    def __new__(cls):
        """Переопределяем создание объекта (паттерн Singleton)"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.tasks = []  # Инициализируем список задач
        return cls._instance  # Возвращаем всегда один и тот же объект

    def add_task(self, task: Task):
        """Добавление задачи в коллекцию"""
        self.tasks.append(task)

    def remove_task(self, task_id: int) -> bool:
        """Удаление задачи по ID"""
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                self.tasks.pop(i)
                return True
        return False

    def get_task(self, task_id: int) -> Optional[Task]:
        """Получение задачи по ID"""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def get_all_tasks(self) -> list:
        """Получение всех задач"""
        return self.tasks

    def get_overdue_tasks(self) -> list:
        """Получение просроченных задач (фильтрация)"""
        return [task for task in self.tasks if task.is_overdue()]

    def clear_all(self):
        """Очистка всех задач (для тестов)"""
        self.tasks.clear()