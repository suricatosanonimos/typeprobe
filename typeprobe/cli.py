"""CLI do typeprobe: run (direto), generate_tests (gerado) e list."""
from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path


def _popular_registry() -> None:
    """Importa examples/demo.py para os decorators registrarem as funções."""
    raiz = Path.cwd()
    for caminho in (raiz, raiz / "examples"):
        if str(caminho) not in sys.path:
            sys.path.insert(0, str(caminho))
    importlib.import_module("demo")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="typeprobe")
    sub = parser.add_subparsers(dest="comando", required=True)

    p_run = sub.add_parser("run", help="roda os testes direto do registry")
    p_run.add_argument("--examples", type=int, default=20)
    p_run.add_argument("--verbose", action="store_true")

    p_gen = sub.add_parser("generate_tests", help="gera arquivos test_*.py")
    p_gen.add_argument("--output", default="tests")
    p_gen.add_argument("--force", action="store_true", help="sobrescreve existentes")

    sub.add_parser("list", help="lista as funções registradas")

    args = parser.parse_args(argv)
    _popular_registry()

    from .registry import REGISTRY

    if args.comando == "list":
        for spec in REGISTRY.values():
            print(f"{spec.qualname}  (@{spec.decorator_name})")
        return 0

    if args.comando == "run":
        from .runner import print_report, run_all

        report = run_all(examples=args.examples)
        print_report(report, verbose=args.verbose)
        return 1 if report.failed else 0

    # generate_tests
    from .generator import generate_tests

    destino = Path(args.output)
    existentes = list(destino.glob("test_*.py")) if destino.exists() else []
    if existentes and not args.force:
        print("Já existem test_*.py no destino; use --force para sobrescrever.")
        return 1
    for arquivo in generate_tests(output_dir=destino):
        print(f"criado: {arquivo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
