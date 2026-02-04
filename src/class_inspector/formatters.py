import json
from typing import Any


class TextFormatter:
    """Форматирование в текстовый формат."""

    @staticmethod
    def format(class_info: object) -> str:
        """Форматириуем данные в текстовый формат."""
        lines = []

        lines.append(f"Class: {class_info.name}")
        if class_info.superclasses:
            lines.append(f"Superclass: {', '.join(class_info.superclasses)}")
        else:
            lines.append("Superclass: None")

        # Поля
        if class_info.fields:
            lines.append("Attributes:")
            for field in class_info.fields:
                type_str = f" ({field.type})" if field.type else ""
                lines.append(f"  - {field.access:10} {field.name}{type_str}")
        else:
            lines.append("Attributes: None")

        # Методы
        if class_info.methods:
            lines.append("Methods:")
            for method in class_info.methods:
                # Формируем строку параметров
                params_str = ", ".join(
                    f"{p.name}: {p.type}" if p.type else p.name for p in method.params
                )
                return_str = f" -> {method.return_type}" if method.return_type else ""
                lines.append(
                    f"  - {method.access:10} {method.name}({params_str}){return_str}"
                )
        else:
            lines.append("Methods: None")

        # Иерархия
        lines.append("Hierarchy:")
        hierarchy_str = TextFormatter._format_hierarchy(class_info.hierarchy, "  ")
        lines.append(hierarchy_str)

        return "\n".join(lines)

    @staticmethod
    def _format_hierarchy(hierarchy: dict[str, Any], indent: str = "") -> str:
        """Рекурсивно форматирует иерархию в виде дерева."""
        lines = []
        for i, (class_name, children) in enumerate(hierarchy.items()):
            is_last = i == len(hierarchy) - 1
            prefix = "└── " if is_last else "├── "

            lines.append(f"{indent}{prefix}{class_name}")

            if children:
                child_indent = indent + ("    " if is_last else "│   ")
                child_str = TextFormatter._format_hierarchy(children, child_indent)
                lines.append(child_str)

        return "\n".join(lines)


class JsonFormatter:
    """Форматирование в JSON."""

    @staticmethod
    def format(class_info: object) -> str:
        """Форматируем данные по классу."""
        data = {
            "class": class_info.name,
            "superclass": (
                class_info.superclasses[0] if class_info.superclasses else None
            ),
            "fields": [
                {"access": field.access, "name": field.name, "type": field.type}
                for field in class_info.fields
            ],
            "methods": [
                {
                    "access": method.access,
                    "name": method.name,
                    "params": [{"name": p.name, "type": p.type} for p in method.params],
                    "returnType": method.return_type,
                }
                for method in class_info.methods
            ],
            "hierarchy": class_info.hierarchy,
        }

        return json.dumps(data, indent=2, ensure_ascii=False)


class FormatterFactory:
    """Фабрика форматтеров."""

    @staticmethod
    def get_formatter(format_type: str) -> JsonFormatter | TextFormatter:
        """Возвращает форматтер."""
        format_type = format_type.upper()
        if format_type == "TEXT":
            return TextFormatter()
        if format_type == "JSON":
            return JsonFormatter()
        error = f"Unsupported format: {format_type}"
        raise ValueError(error)
