import asyncio
import json
import os
from dataclasses import dataclass


@dataclass
class Student:
    """Класс для бенчмарков."""

    student_id: int
    name: str
    age: int

    def get_name(self) -> str:
        """Метод для тестирования производительности."""
        return self.name

    async def get_name_async(self) -> str:
        """Асинхронная версия метода."""
        await asyncio.sleep(0)  # Имитация асинхронной операции
        return self.name


# Глобальные переменные для тестирования
students_list: list[Student] = []
students_dict: dict[int, Student] = {}
DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "student_data.json")


def initialize_benchmark_data(n: int = 1000) -> None:
    """Инициализация данных для бенчмарков."""
    global students_list, students_dict

    students_list = []
    students_dict = {}

    for i in range(n):
        student = Student(student_id=i, name=f"Student_{i}", age=18 + (i % 10))
        students_list.append(student)
        students_dict[i] = student

    # Сохраняем данные в файл для теста чтения из файла
    data_to_save = [
        {"student_id": s.student_id, "name": s.name, "age": s.age}
        for s in students_list[:100]  # Сохраняем только 100 записей
    ]

    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(data_to_save, f)


def cleanup_benchmark_data() -> None:
    """Очистка данных после тестов."""
    global students_list, students_dict
    students_list = []
    students_dict = {}

    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
