"""Os 5 decorators do protótipo.

Cada um só descreve: como gerar inputs, quais invariantes devem valer
e quais exceções são esperadas. Nenhum deles roda teste algum.
"""
from __future__ import annotations

import itertools
from typing import Any, Callable

from .registry import Generator, typeprobe_decorator


def _cycle(values: list[Any]) -> Generator:
    """Generator simples e determinístico: gira pela lista de valores."""
    iterator = itertools.cycle(values)
    return lambda: next(iterator)


# --- Invariantes nomeadas (legíveis na apresentação) -----------------------

def _id_presente(result: Any) -> bool:
    return result.id is not None


def _email_minusculo(result: Any) -> bool:
    return result.email == result.email.lower()


def _retorno_bool(result: Any) -> bool:
    return isinstance(result, bool)


def _slug_minusculo(result: str) -> bool:
    return result == result.lower()


def _slug_sem_espaco(result: str) -> bool:
    return " " not in result


def _slug_ascii(result: str) -> bool:
    return result.isascii()


def _ordenado(result: list, kwargs: dict[str, Any]) -> bool:
    return result == sorted(kwargs["items"])


def _mesmo_tamanho(result: list, kwargs: dict[str, Any]) -> bool:
    return len(result) == len(kwargs["items"])


def _nao_none(result: Any) -> bool:
    return result is not None


# --- Os 5 decorators (uso sem argumentos: @test_slugify) -------------------

def test_user_creation(func: Callable[..., Any]) -> Callable[..., Any]:
    """Função que cria usuário: email válido, idade 0..150, ValueError fora disso."""
    return typeprobe_decorator(
        name="test_user_creation",
        generators={
            "email": _cycle(["Ana@Exemplo.com", "bob@teste.org", "C@D.IO"]),
            # Inclui idades inválidas de propósito, para cobrir o ValueError.
            "age": _cycle([30, 0, 150, 25, -5, 200]),
        },
        invariants=[_id_presente, _email_minusculo],
        raises=[ValueError],
    )(func)


def test_email_validation(func: Callable[..., Any]) -> Callable[..., Any]:
    """Função que valida email: sempre devolve bool, nunca levanta."""
    return typeprobe_decorator(
        name="test_email_validation",
        generators={
            "email": _cycle(
                ["a@b.com", "sem-arroba", "", "x@y", "ok@dominio.com.br", "@@"]
            )
        },
        invariants=[_retorno_bool],
        raises=[],
        pure=True,
    )(func)


def test_slugify(func: Callable[..., Any]) -> Callable[..., Any]:
    """Texto -> slug: minúsculo, sem espaços, só ASCII."""
    return typeprobe_decorator(
        name="test_slugify",
        generators={
            "text": _cycle(
                ["Olá Mundo", "", "Açaí & Café!", "  espaços  ", "Ünïcödé", "já-é-slug"]
            )
        },
        invariants=[_slug_minusculo, _slug_sem_espaco, _slug_ascii],
        raises=[],
        pure=True,
    )(func)


def test_sort(func: Callable[..., Any]) -> Callable[..., Any]:
    """Ordenação: resultado ordenado e com o mesmo tamanho da entrada."""
    return typeprobe_decorator(
        name="test_sort",
        generators={
            "items": _cycle(
                [[3, 1, 2], [], [1, 2, 3], ["b", "a", "c"], [5, -1, 5], ["z"]]
            )
        },
        invariants=[_ordenado, _mesmo_tamanho],
        raises=[],
        pure=True,
    )(func)


def test_crud(func: Callable[..., Any]) -> Callable[..., Any]:
    """Operação CRUD sobre dict: retorno não-None, KeyError se faltar chave."""
    return typeprobe_decorator(
        name="test_crud",
        generators={
            "data": _cycle(
                [
                    {"id": 1, "name": "Ana"},
                    {"id": 2, "name": "Bob"},
                    {"name": "sem id"},  # dispara o KeyError esperado
                    {"id": 3},
                ]
            )
        },
        invariants=[_nao_none],
        raises=[KeyError],
    )(func)
