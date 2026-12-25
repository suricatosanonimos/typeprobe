"""Registry global e decorator base do typeprobe.

A ideia central: o decorator NÃO testa nada. Ele só registra a função
e seus metadados num dicionário em memória e devolve a função original,
intacta (no-op em produção). Quem testa é o CLI, depois.
"""
from __future__ import annotations

import functools
import os
from dataclasses import dataclass, field
from typing import Any, Callable

# Um generator é uma função sem argumentos que devolve um valor de teste.
Generator = Callable[[], Any]
# Uma invariante recebe o resultado (e opcionalmente os kwargs usados)
# e devolve True se a propriedade se mantém.
Invariant = Callable[..., bool]


@dataclass
class TestSpec:
    """Tudo o que o typeprobe sabe sobre uma função decorada."""

    func: Callable[..., Any]
    decorator_name: str
    generators: dict[str, Generator] = field(default_factory=dict)
    invariants: list[Invariant] = field(default_factory=list)
    raises: list[type[Exception]] = field(default_factory=list)
    pure: bool = False

    @property
    def qualname(self) -> str:
        return self.func.__qualname__


# Registry global: qualname -> TestSpec. Populado no import dos módulos
# que usam os decorators.
REGISTRY: dict[str, TestSpec] = {}


def register(spec: TestSpec) -> TestSpec:
    """Adiciona um TestSpec ao registry, sem duplicar qualname."""
    REGISTRY.setdefault(spec.qualname, spec)
    if os.environ.get("TYPEPROBE_DEBUG") == "1":
        print(f"registrado: {spec.qualname}")
    return REGISTRY[spec.qualname]


def typeprobe_decorator(
    name: str,
    generators: dict[str, Generator] | None = None,
    invariants: list[Invariant] | None = None,
    raises: list[type[Exception]] | None = None,
    pure: bool = False,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Cria um decorator que registra a função e a devolve sem tocar nela."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        register(
            TestSpec(
                func=func,
                decorator_name=name,
                generators=generators or {},
                invariants=invariants or [],
                raises=raises or [],
                pure=pure,
            )
        )

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # No-op em produção: nenhuma interceptação, nenhum teste.
            return func(*args, **kwargs)

        return wrapper

    return decorator
