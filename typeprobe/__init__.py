"""typeprobe — protótipo didático de testes via type hints + decorators."""
from .decorators import (
    test_crud,
    test_email_validation,
    test_slugify,
    test_sort,
    test_user_creation,
)
from .registry import REGISTRY, TestSpec, register

__all__ = [
    "REGISTRY",
    "TestSpec",
    "register",
    "test_crud",
    "test_email_validation",
    "test_slugify",
    "test_sort",
    "test_user_creation",
]
