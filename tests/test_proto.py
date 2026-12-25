"""Testes mínimos do próprio protótipo."""
import sys
from pathlib import Path

_RAIZ = Path(__file__).resolve().parent.parent
for _p in (_RAIZ, _RAIZ / "examples"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import demo  # noqa: E402,F401  (popula o registry)
from typeprobe.generator import generate_tests  # noqa: E402
from typeprobe.registry import REGISTRY  # noqa: E402
from typeprobe.runner import run_all  # noqa: E402


def test_registry_populado():
    assert len(REGISTRY) == 5


def test_run_all_passa():
    report = run_all(examples=20)
    assert report.failed == 0, report.failures


def test_generate_tests_cria_arquivos(tmp_path):
    criados = generate_tests(output_dir=tmp_path)
    nomes = {p.name for p in criados}
    assert "conftest.py" in nomes
    assert any(nome.startswith("test_") for nome in nomes)
