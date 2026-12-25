"""Exemplo com os 5 decorators do typeprobe.

Repare: as funções são normais. O decorator só registra metadados;
quem testa é `typeprobe run` ou os arquivos de `typeprobe generate_tests`.

Como funciona este arquivo (leia antes de rodar):

1. Ao importar este módulo, cada decorator registra sua função no
   REGISTRY (nome -> metadados: como gerar inputs, quais invariantes
   devem valer, quais exceções são esperadas). A função em si volta
   intacta: em produção o decorator é um no-op.

2. O CLI (`python -m typeprobe.cli run`) importa ESTE arquivo para
   popular o registry e só então testa. Por isso uma função decorada
   em outro arquivo que ninguém importa não aparece nos testes: o
   registry vive na memória do processo que importou o módulo.
   (Numa versão real, o CLI varreria o projeto inteiro, como o
   pytest faz com test_*.py.)

3. Os inputs de teste são gerados automaticamente a partir de listas
   de exemplos embutidas em cada decorator (ex.: "Olá Mundo",
   "Açaí & Café!"), sorteadas/repetidas até completar 20 por função.
   Numa versão real, quem geraria os inputs seria o Hypothesis.

As duas versões de `slugify` abaixo mostram a ideia na prática:
- a versão CORRETA está comentada;
- a versão ativa tem um BUG proposital (só troca espaço por hífen,
  sem baixar a caixa nem remover acentos).
Rodando `python -m typeprobe.cli run`, o typeprobe gera inputs,
chama a função bugada e aponta as invariantes violadas
(minúsculo, ASCII, sem espaços) — mesmo a função nunca dando crash.
Para todos os testes passarem, comente a versão bugada e
descomente a correta.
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


# Versão CORRETA do slugify (comentada). Descomente esta e comente a
# bugada abaixo para todos os testes passarem.
#
# @test_slugify
# def slugify(text: str) -> str:
#     """Transforma texto em slug ASCII, minúsculo e sem espaços."""
#     ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
#     return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


# Versão com BUG proposital, apenas para fins de entendimento:
# ela "funciona" (não dá erro), mas devolve resultado errado
# ("Olá Mundo" -> "Olá-Mundo", com maiúscula e acento).
# Quem caça esse erro de lógica é o typeprobe, conferindo as
# invariantes do decorator contra os inputs gerados.
@test_slugify
def slugify(text: str) -> str:
    return text.replace(" ", "-")  # BUG proposital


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
