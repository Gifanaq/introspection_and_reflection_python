"""Тесты для Class Inspector."""

import json
from dataclasses import dataclass

import pytest

from src.class_inspector.formatters import FormatterFactory
from src.class_inspector.generator import InstanceGenerator
from src.class_inspector.inspector import ClassInspector


# Тестовые классы
@dataclass
class Person:
    """Класс человек."""

    name: str
    age: int


class Employee(Person):
    """Класс работника."""

    def __init__(self, name: str, age: int) -> None:
        super().__init__(name, age)
        self._salary = 50000

    def get_salary(self) -> int:
        """Возвращает зарплату."""
        return self._salary

    def _protected_method(self) -> str:
        return "protected"


@dataclass
class Project:
    """Класс проекта."""

    title: str
    budget: float
    tags: list[str] = None


def test_inspect_person() -> None:
    """Тест инспекции dataclass."""
    fields = 2
    class_info = ClassInspector.inspect(Person)

    assert class_info.name == "Person"
    assert len(class_info.fields) >= fields
    assert any(f.name == "name" for f in class_info.fields)
    assert any(f.name == "age" for f in class_info.fields)


def test_inspect_employee() -> None:
    """Тест инспекции класса с наследованием."""
    class_info = ClassInspector.inspect(Employee)

    assert class_info.name == "Employee"
    assert "Person" in class_info.superclasses
    assert any(m.name == "get_salary" for m in class_info.methods)


def test_text_formatter() -> None:
    """Тест текстового форматтера."""
    class_info = ClassInspector.inspect(Person)
    formatter = FormatterFactory.get_formatter("TEXT")
    result = formatter.format(class_info)

    assert "Class: Person" in result
    assert "Attributes:" in result
    assert "name" in result
    assert "age" in result


def test_json_formatter() -> None:
    """Тест JSON форматтера."""
    class_info = ClassInspector.inspect(Person)
    formatter = FormatterFactory.get_formatter("JSON")
    result = formatter.format(class_info)

    data = json.loads(result)
    assert data["class"] == "Person"
    assert isinstance(data["fields"], list)
    assert isinstance(data["methods"], list)
    assert isinstance(data["hierarchy"], dict)


def test_formatter_factory() -> None:
    """Тест фабрики форматтеров."""
    text_formatter = FormatterFactory.get_formatter("TEXT")
    assert text_formatter is not None

    json_formatter = FormatterFactory.get_formatter("JSON")
    assert json_formatter is not None


def test_instance_generator() -> None:
    """Тест генератора экземпляров."""
    generator = InstanceGenerator(max_depth=2)

    instance = generator.create(Person)
    assert instance is not None
    assert isinstance(instance, Person)
    assert isinstance(instance.name, str)
    assert isinstance(instance.age, int)


def test_access_modifiers() -> None:
    """Тест определения модификаторов доступа."""
    class_info = ClassInspector.inspect(Employee)

    # Проверяем protected метод
    protected_methods = [m for m in class_info.methods if m.name.startswith("_")]
    assert len(protected_methods) > 0


def test_hierarchy() -> None:
    """Тест построения иерархии."""
    class_info = ClassInspector.inspect(Employee)

    assert class_info.hierarchy is not None
    assert "Employee" in str(class_info.hierarchy)


def test_complex_dataclass() -> None:
    """Тест инспекции сложного dataclass."""
    class_info = ClassInspector.inspect(Project)

    assert class_info.name == "Project"
    field_names = [f.name for f in class_info.fields]
    assert "title" in field_names
    assert "budget" in field_names
    assert "tags" in field_names


def test_formatter_error() -> None:
    """Тест ошибки при неправильном формате."""
    with pytest.raises(ValueError) as exc_info:
        FormatterFactory.get_formatter("INVALID")

    # Проверка текста ошибки
    assert "Unsupported format" in str(exc_info.value)
