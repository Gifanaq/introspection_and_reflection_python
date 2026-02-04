import asyncio
import json
import os

from pytest_benchmark.fixture import BenchmarkFixture

from .student import Student


class TestBenchmarks:
    """Бенчмарк-тесты для различных способов получения имени студента."""

    def test_get_name_attribute(self, benchmark: BenchmarkFixture) -> None:
        """Тест 1: Прямой вызов метода get_name()."""
        student = Student(student_id=1, name="Test Student", age=20)

        def run_test() -> str:
            return student.get_name()

        result = benchmark(run_test)
        assert result == "Test Student"

    def test_get_name_asyncio(self, benchmark: BenchmarkFixture) -> None:
        """Тест 2: Асинхронный вызов через asyncio.run()."""
        student = Student(student_id=1, name="Test Student", age=20)

        def run_test() -> None:
            return asyncio.run(student.get_name_async())

        result = benchmark(run_test)
        assert result == "Test Student"

    def test_get_name_from_list_by_id(self, benchmark: BenchmarkFixture) -> None:
        """Тест 3: Поиск в списке по ID."""
        # Создаем список студентов для поиска
        students = [
            Student(student_id=i, name=f"Student_{i}", age=18 + (i % 10))
            for i in range(1000)
        ]
        target_id = 500  # Ищем средний элемент

        def run_test() -> None:
            for student in students:
                if student.student_id == target_id:
                    return student.get_name()
            return None

        result = benchmark(run_test)
        assert result == "Student_500"

    def test_get_name_from_dict_by_id(self, benchmark: BenchmarkFixture) -> None:
        """Тест 4: Поиск в словаре по ID."""
        # Создаем словарь студентов
        students = {
            i: Student(student_id=i, name=f"Student_{i}", age=18 + (i % 10))
            for i in range(1000)
        }
        target_id = 500

        def run_test() -> None:
            student = students.get(target_id)
            if student:
                return student.get_name()
            return None

        result = benchmark(run_test)
        assert result == "Student_500"

    def test_get_name_from_file(self, benchmark: BenchmarkFixture) -> None:
        """Тест 5: Чтение из файла JSON."""
        # Создаем временный файл
        import tempfile

        # Создаем тестовые данные
        test_data = [
            {"student_id": i, "name": f"Student_{i}", "age": 18 + (i % 10)}
            for i in range(100)
        ]

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(test_data, f)
            temp_file = f.name

        try:

            def run_test() -> None:
                with open(temp_file) as f:
                    data = json.load(f)

                # Ищем студента с ID 50
                for item in data:
                    if item["student_id"] == 50:
                        return item["name"]
                return None

            result = benchmark(run_test)
            assert result == "Student_50"
        finally:
            # Удаляем временный файл
            os.unlink(temp_file)

    def test_direct_attribute_access(self, benchmark: BenchmarkFixture) -> None:
        """Тест 6: Прямой доступ к атрибуту."""
        student = Student(student_id=1, name="Test Student", age=20)

        def run_test() -> str:
            return student.name

        result = benchmark(run_test)
        assert result == "Test Student"
