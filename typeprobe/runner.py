"""Modo direto: varre o registry e roda os testes na hora."""
from __future__ import annotations

import inspect
import itertools
from dataclasses import dataclass, field
from typing import Any

from .registry import REGISTRY, TestSpec

# Valores de fallback por type hint, quando não há generator declarado.
_FALLBACK: dict[type, list[Any]] = {
    int: [-1, 0, 1, 42, 2**31],
    str: ["", "a", "abc", "ç", "  "],
    float: [0.0, -1.5, 3.14],
    bool: [True, False],
    list: [[], [1], [3, 1, 2]],
    dict: [{}, {"id": 1}],
}


@dataclass
class Report:
    total: int = 0
    passed: int = 0
    failed: int = 0
    failures: list[dict[str, Any]] = field(default_factory=list)


def sample_inputs(spec: TestSpec, n: int) -> list[dict[str, Any]]:
    """Gera n conjuntos de kwargs: generators declarados ou fallback por hint."""
    hints = {}
    try:
        hints = inspect.signature(spec.func).parameters
    except (TypeError, ValueError):
        pass
    columns: dict[str, list[Any]] = {}
    for name, param in hints.items():
        if name in spec.generators:
            columns[name] = [spec.generators[name]() for _ in range(n)]
        else:
            values = _FALLBACK.get(param.annotation, [None])  # type: ignore[arg-type]
            columns[name] = list(itertools.islice(itertools.cycle(values), n))
    return [{name: columns[name][i] for name in columns} for i in range(n)]


def _check_invariants(spec: TestSpec, result: Any, kwargs: dict[str, Any]) -> str | None:
    """Devolve o motivo da falha, ou None se todas as invariantes valerem."""
    for invariant in spec.invariants:
        try:
            ok = (
                invariant(result, kwargs)
                if len(inspect.signature(invariant).parameters) > 1
                else invariant(result)
            )
        except Exception as exc:  # invariante que explode também é falha
            return f"invariante {invariant.__name__} levantou {exc!r}"
        if not ok:
            return f"invariante {invariant.__name__} violada (resultado={result!r})"
    return None


def _run_spec(spec: TestSpec, n: int, report: Report) -> None:
    seen_raises: set[type[Exception]] = set()
    for kwargs in sample_inputs(spec, n):
        report.total += 1
        try:
            result = spec.func(**kwargs)
        except tuple(spec.raises) as exc:  # exceção declarada: ok
            seen_raises.add(type(exc))
            report.passed += 1
            continue
        except Exception as exc:  # exceção NÃO declarada: falha
            report.failed += 1
            report.failures.append(
                {"qualname": spec.qualname, "input": kwargs, "motivo": f"exceção não declarada: {exc!r}"}
            )
            continue
        motivo = _check_invariants(spec, result, kwargs)
        if motivo:
            report.failed += 1
            report.failures.append({"qualname": spec.qualname, "input": kwargs, "motivo": motivo})
        else:
            report.passed += 1
    # Cobertura: cada exceção declarada precisa aparecer ao menos uma vez.
    for exc_type in spec.raises:
        report.total += 1
        if exc_type in seen_raises:
            report.passed += 1
        else:
            report.failed += 1
            report.failures.append(
                {"qualname": spec.qualname, "input": {}, "motivo": f"{exc_type.__name__} declarada nunca foi levantada"}
            )


def run_all(registry: dict[str, TestSpec] | None = None, examples: int = 20) -> Report:
    """Roda todos os TestSpecs do registry com `examples` inputs cada."""
    report = Report()
    for spec in (registry or REGISTRY).values():
        _run_spec(spec, examples, report)
    return report


def print_report(report: Report, verbose: bool = False) -> None:
    verde, vermelho, reset = "\033[92m", "\033[91m", "\033[0m"
    cor = verde if report.failed == 0 else vermelho
    print(f"{cor}{report.passed}/{report.total} passaram, {report.failed} falharam{reset}")
    for failure in report.failures:
        print(f"{vermelho}FALHA{reset} {failure['qualname']} input={failure['input']} -> {failure['motivo']}")
    if verbose and not report.failures:
        print(f"{verde}Nenhuma falha.{reset}")
