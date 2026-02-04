import datetime
import inspect
import random
import string
from typing import Any, get_args, get_origin, get_type_hints


class InstanceGenerator:
    """Генератор экземпляров классов с заполненными полями."""

    def __init__(self, max_depth: int = 3) -> None:
        self.max_depth = max_depth

    def create(self, clazz: type) -> Any:
        """Создает экземпляр класса с заполненными полями."""
        try:
            return self._create_instance(clazz, current_depth=0)
        except Exception:
            return None

    def _create_instance(self, clazz: type, current_depth: int) -> Any:
        """Рекурсивно создает экземпляр."""
        if current_depth >= self.max_depth:
            return None

        # Для классов без своего __init__ (или с object.__init__)
        if not hasattr(clazz, "__init__") or clazz.__init__ is object.__init__:
            return clazz()

        # Получаем сигнатуру __init__
        sig = inspect.signature(clazz.__init__)

        # Получаем аннотации
        try:
            type_hints = get_type_hints(clazz)
        except:
            type_hints = {}

        # Собираем аргументы для вызова __init__
        init_args = {}

        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue

            # Определяем тип параметра
            param_type = type_hints.get(param_name, Any)

            # Генерируем значение в зависимости от типа
            value = self._generate_value(param_type, current_depth + 1)

            # Если параметр обязательный ИЛИ мы сгенерировали не-None значение
            if param.default == inspect.Parameter.empty or value is not None:
                init_args[param_name] = value

        # Пробуем создать экземпляр
        try:
            return clazz(**init_args)
        except TypeError:
            # Если не получилось, пробуем создать с минимальным набором аргументов
            minimal_args = {}
            for param_name, param in sig.parameters.items():
                if param_name == "self":
                    continue

                if param.default == inspect.Parameter.empty:
                    param_type = type_hints.get(param_name, Any)
                    value = self._generate_value(param_type, current_depth + 1)
                    if value is not None:
                        minimal_args[param_name] = value

            try:
                return clazz(**minimal_args)
            except:
                # Если всё равно не получается, возвращаем None
                return None

    def _generate_value(self, field_type: Any, current_depth: int) -> Any:
        """Генерирует значение для типа."""
        # Обработка Optional
        origin = get_origin(field_type)
        args = get_args(field_type)

        if origin is not None:

            if origin.__name__ == "Union" and len(args) == 2 and type(None) in args:
                non_none_type = args[0] if args[1] is type(None) else args[1]
                return self._generate_value(non_none_type, current_depth)

            if origin is list:
                item_type = args[0] if args else Any
                return [
                    self._generate_value(item_type, current_depth + 1)
                    for _ in range(random.randint(1, 3))
                ]

            if origin is dict:
                key_type = args[0] if len(args) > 0 else str
                value_type = args[1] if len(args) > 1 else Any
                return {
                    self._generate_value(
                        key_type, current_depth + 1
                    ): self._generate_value(value_type, current_depth + 1)
                    for _ in range(random.randint(1, 2))
                }

        # Базовые типы
        if field_type is str or field_type == "str":
            return "".join(random.choices(string.ascii_letters, k=8))

        if field_type is int or field_type == "int":
            return random.randint(1, 1000)

        if field_type is float or field_type == "float":
            return round(random.uniform(1.0, 100.0), 2)

        if field_type is bool or field_type == "bool":
            return random.choice([True, False])

        if field_type is datetime.datetime or field_type == "datetime.datetime":
            return datetime.datetime.now()

        if field_type is datetime.date or field_type == "datetime.date":
            return datetime.date.today()

        # Для неизвестных типов или Any
        if field_type is Any:
            return "generated_value"

        # Для классов (вложенные объекты)
        if isinstance(field_type, type):
            return self._create_instance(field_type, current_depth + 1)

        # По умолчанию
        return None
