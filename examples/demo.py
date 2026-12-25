"""Exemplo com os 5 decorators do typeprobe.

Repare: as funções são normais. O decorator só registra metadados;
quem testa é `typeprobe run` ou os arquivos de `typeprobe generate_tests`.
"""
from __future__ import annotations

import itertools
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

# Permite rodar `python examples/demo.py` direto da raiz do projeto.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from typeprobe import (  # noqa: E402
    REGISTRY,
    test_crud,
    test_email_validation,
    test_slugify,
    test_sort,
    test_user_creation,
)


@dataclass
class User:
    id: int
    email: str
    age: int
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


_ids = itertools.count(1)


@test_user_creation
def create_user(email: str, age: int) -> User:
    """Cria um usuário; idade fora de 0..150 levanta ValueError."""
    if not 0 <= age <= 150:
        raise ValueError(f"idade inválida: {age}")
    if "@" not in email:
        raise ValueError(f"email inválido: {email}")
    return User(id=next(_ids), email=email.lower(), age=age)


@test_email_validation
def validate_email(email: str) -> bool:
    """Valida o formato básico de um email. Sempre devolve bool."""
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


@test_slugify
def slugify(text: str) -> str:
    """Transforma texto em slug ASCII, minúsculo e sem espaços."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


@test_sort
def sort_items(items: list) -> list:
    """Devolve uma cópia ordenada da lista."""
    return sorted(items)


@test_crud
def crud_create(data: dict) -> dict:
    """'Cria' um registro a partir do dict; sem 'id', levanta KeyError."""
    registro = {"id": data["id"], **data}
    return registro


if __name__ == "__main__":
    print(f"registry populado: {len(REGISTRY)} funções")
    for qualname in REGISTRY:
        print(f" - {qualname}")
