"""CLI для Class Inspector."""

import argparse
import importlib
import sys


def import_class(class_path: str) -> type:
    """Импортирует класс по полному пути."""
    try:
        module_path, class_name = class_path.rsplit(".", 1)
        module = importlib.import_module(module_path)
        return getattr(module, class_name)
    except (ImportError, AttributeError, ValueError) as e:
        error = f"Cannot import class '{class_path}': {e}"
        raise ImportError(error)


def parse_args() -> argparse.Namespace:
    """Парсит аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Class Inspector - утилита для анализа структуры классов"
    )

    parser.add_argument(
        "--class",
        "-c",
        dest="class_path",
        required=True,
        help="Полное имя класса (например, 'mymodule.MyClass')",
    )

    parser.add_argument(
        "--format",
        "-f",
        default="TEXT",
        choices=["TEXT", "JSON"],
        help="Формат вывода (TEXT или JSON)",
    )

    parser.add_argument(
        "--create-instance",
        action="store_true",
        help="Создать экземпляр класса с заполненными полями",
    )

    return parser.parse_args()


def main() -> int:
    """Основная функция CLI."""
    args = parse_args()

    try:
        # Импортируем необходимые модули
        from src.class_inspector.formatters import FormatterFactory
        from src.class_inspector.generator import InstanceGenerator
        from src.class_inspector.inspector import ClassInspector

        # Импортируем целевой класс
        target_class = import_class(args.class_path)

        # Инспектируем класс
        class_info = ClassInspector.inspect(target_class)

        # Форматируем вывод
        formatter = FormatterFactory.get_formatter(args.format)
        output = formatter.format(class_info)

        print(output)

        # Создаем экземпляр если требуется
        if args.create_instance:
            print("\n" + "=" * 50)
            print("Сгенерированный экземпляр:")
            print("=" * 50)

            generator = InstanceGenerator()
            instance = generator.create(target_class)

            if instance is not None:
                print(f"\nЭкземпляр {args.class_path}:")
                print(f"Тип: {type(instance)}")

                if hasattr(instance, "__dict__"):
                    print("\nЗначения полей:")
                    for key, value in instance.__dict__.items():
                        print(f"  {key}: {value!r}")
            else:
                print("Не удалось создать экземпляр(превышена глубина рекурсии)")

        return 0

    except ImportError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"Непредвиденная ошибка: {e}", file=sys.stderr)
        return 1
