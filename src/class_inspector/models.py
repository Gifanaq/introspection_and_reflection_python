from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AccessModifier(Enum):
    """Модификаторы доступа."""

    PUBLIC = "public"
    PRIVATE = "private"
    PROTECTED = "protected"
    DUNDER = "dunder"


@dataclass
class ParameterInfo:
    """Информация о параметре метода."""

    name: str
    type: str | None = None
    default: str | None = None


@dataclass
class FieldInfo:
    """Информация о поле класса."""

    access: AccessModifier
    name: str
    type: str | None = None
    value: Any | None = None


@dataclass
class MethodInfo:
    """Информация о методе класса."""

    access: AccessModifier
    name: str
    params: list[ParameterInfo] = field(default_factory=list)
    return_type: str | None = None


@dataclass
class ClassInfo:
    """Полная информация о классе."""

    name: str
    module: str
    superclasses: list[str] = field(default_factory=list)
    fields: list[FieldInfo] = field(default_factory=list)
    methods: list[MethodInfo] = field(default_factory=list)
    annotations: dict[str, str] = field(default_factory=dict)
    hierarchy: dict[str, Any] = field(default_factory=dict)
