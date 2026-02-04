import ast
import inspect
from dataclasses import fields as dataclass_fields
from dataclasses import is_dataclass
from typing import Any, get_args, get_origin, get_type_hints


class ClassInspector:
    """Основной класс для интроспекции классов."""

    @staticmethod
    def _get_access_modifier(name: str) -> str:
        """Определяет модификатор доступа по имени."""
        if name.startswith("__") and name.endswith("__"):
            return "dunder"
        if name.startswith("__"):
            return "private"
        if name.startswith("_"):
            return "protected"
        return "public"

    @staticmethod
    def _get_type_name(type_obj: Any) -> str:
        """Преобразует тип в строковое представление."""
        if type_obj is None or type_obj is type(None):
            return "None"

        # Обработка Optional
        origin = get_origin(type_obj)
        length_args = 2
        if origin is not None:
            args = get_args(type_obj)

            # Optional[T] это Union[T, None]
            if (
                hasattr(origin, "__name__")
                and origin.__name__ == "Union"
                and len(args) == length_args
                and type(None) in args
            ):
                non_none = args[0] if args[1] is type(None) else args[1]
                return f"Optional[{ClassInspector._get_type_name(non_none)}]"

            # List[T], Dict[K, V] и т.д.
            args_str = ", ".join(ClassInspector._get_type_name(arg) for arg in args)
            origin_name = getattr(origin, "__name__", str(origin))
            return f"{origin_name}[{args_str}]"

        # Для обычных типов
        if hasattr(type_obj, "__name__"):
            return type_obj.__name__
        return str(type_obj)

    @classmethod
    def _extract_fields_from_init(cls, class_type: type) -> set:
        """Извлекает имена полей из __init__ метода."""
        field_names = set()

        if not hasattr(class_type, "__init__"):
            return field_names

        try:
            # Получаем исходный код __init__
            source = inspect.getsource(class_type.__init__)

            # Парсим AST
            tree = ast.parse(source)

            for node in ast.walk(tree):
                # Ищем присваивания атрибутов: self.attr = value
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Attribute):
                            if (
                                isinstance(target.value, ast.Name)
                                and target.value.id == "self"
                            ):
                                field_names.add(target.attr)

                # Ищем аннотации: self.attr: type
                elif isinstance(node, ast.AnnAssign):
                    if isinstance(node.target, ast.Attribute):
                        if (
                            isinstance(node.target.value, ast.Name)
                            and node.target.value.id == "self"
                        ):
                            field_names.add(node.target.attr)

        except (SyntaxError, TypeError, OSError):
            # Если не получилось распарсить, используем сигнатуру
            try:
                sig = inspect.signature(class_type.__init__)
                for param_name in sig.parameters:
                    if param_name not in ["self", "args", "kwargs"]:
                        field_names.add(param_name)
            except:
                pass

        return field_names

    @classmethod
    def inspect(cls, class_type: type) -> dict:
        """Анализирует структуру класса."""
        from src.class_inspector.models import (
            ClassInfo,
            FieldInfo,
            MethodInfo,
            ParameterInfo,
        )

        class_name = class_type.__name__
        module_name = class_type.__module__

        # Получаем родительские классы
        superclasses = [
            base.__name__ for base in class_type.__bases__ if base != object
        ]

        # Получаем аннотации
        try:
            annotations = get_type_hints(class_type)
        except:
            annotations = {}

        # Извлекаем поля из __init__
        init_fields = cls._extract_fields_from_init(class_type)

        # Собираем информацию о полях
        fields = []
        processed_fields = set()

        # 1. Для dataclass
        if is_dataclass(class_type):
            for field in dataclass_fields(class_type):
                access = cls._get_access_modifier(field.name)
                field_type = None
                if hasattr(field, "type") and field.type:
                    field_type = cls._get_type_name(field.type)
                elif field.name in annotations:
                    field_type = cls._get_type_name(annotations[field.name])

                fields.append(
                    FieldInfo(
                        access=access, name=field.name, type=field_type, value=None
                    )
                )
                processed_fields.add(field.name)

        # 2. Поля из аннотаций
        for attr_name, attr_type in annotations.items():
            if (
                attr_name not in ["return", "self"]
                and attr_name not in processed_fields
            ):
                access = cls._get_access_modifier(attr_name)
                fields.append(
                    FieldInfo(
                        access=access,
                        name=attr_name,
                        type=cls._get_type_name(attr_type),
                        value=None,
                    )
                )
                processed_fields.add(attr_name)

        # 3. Поля из __init__ которые еще не добавлены
        for field_name in init_fields:
            if field_name not in processed_fields:
                access = cls._get_access_modifier(field_name)
                field_type = None
                if field_name in annotations:
                    field_type = cls._get_type_name(annotations[field_name])

                fields.append(
                    FieldInfo(
                        access=access, name=field_name, type=field_type, value=None
                    )
                )
                processed_fields.add(field_name)

        # 4. Поля экземпляра из __dict__ (только для не-dataclass)
        if not is_dataclass(class_type):
            # Проверяем инициализацию в классе
            for attr_name in dir(class_type):
                if (
                    attr_name.startswith("_") and not attr_name.startswith("__")
                ) or attr_name in processed_fields:
                    continue

                attr_value = getattr(class_type, attr_name, None)
                if not callable(attr_value) and not isinstance(attr_value, type):
                    # Пропускаем системные атрибуты
                    if attr_name not in [
                        "__annotations__",
                        "__dict__",
                        "__doc__",
                        "__module__",
                        "__weakref__",
                    ]:
                        access = cls._get_access_modifier(attr_name)
                        field_type = None
                        if attr_name in annotations:
                            field_type = cls._get_type_name(annotations[attr_name])

                        fields.append(
                            FieldInfo(
                                access=access,
                                name=attr_name,
                                type=field_type,
                                value=attr_value,
                            )
                        )

        # Собираем информацию о методах
        methods = []
        for name, method in inspect.getmembers(
            class_type, predicate=inspect.isfunction
        ):
            access = cls._get_access_modifier(name)

            # Получаем сигнатуру метода
            try:
                sig = inspect.signature(method)
            except:
                continue

            params = []
            for param_name, param in sig.parameters.items():
                param_type = None
                if param.annotation != inspect.Parameter.empty:
                    param_type = cls._get_type_name(param.annotation)

                param_default = None
                if param.default != inspect.Parameter.empty:
                    param_default = str(param.default)

                params.append(
                    ParameterInfo(
                        name=param_name, type=param_type, default=param_default
                    )
                )

            # Получаем тип возвращаемого значения
            return_type = None
            if sig.return_annotation != inspect.Signature.empty:
                return_type = cls._get_type_name(sig.return_annotation)

            # Добавляем метод
            methods.append(
                MethodInfo(
                    access=access, name=name, params=params, return_type=return_type
                )
            )

        # Строим иерархию наследования
        hierarchy = cls._build_hierarchy(class_type)

        return ClassInfo(
            name=class_name,
            module=module_name,
            superclasses=superclasses,
            fields=fields,
            methods=methods,
            annotations={k: cls._get_type_name(v) for k, v in annotations.items()},
            hierarchy=hierarchy,
        )

    @classmethod
    def _build_hierarchy(cls, class_type: type) -> dict[str, Any]:
        """Строит иерархию наследования в виде дерева."""

        def recursive_build(current_class: type) -> dict[str, Any]:
            result = {}
            for base in current_class.__bases__:
                if base != object and base.__module__ != "builtins":
                    result[base.__name__] = recursive_build(base)
            return result

        return {class_type.__name__: recursive_build(class_type)}
