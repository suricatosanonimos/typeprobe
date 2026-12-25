"""Modo gerado: escreve arquivos test_*.py versionáveis para o pytest."""
from __future__ import annotations

import re
from pathlib import Path

from .registry import REGISTRY, TestSpec
from .runner import sample_inputs

_HEADER = "# Gerado automaticamente por typeprobe — NÃO EDITE\n"
_CONFTEST = '''"""Conftest mínimo gerado pelo typeprobe: põe a raiz e examples/ no path."""
import sys
from pathlib import Path

_RAIZ = Path(__file__).resolve().parent.parent
for _p in (_RAIZ, _RAIZ / "examples"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
'''


def _safe_name(qualname: str) -> str:
    return re.sub(r"\W+", "_", qualname).strip("_").lower()


def _render(spec: TestSpec, inputs: list[dict]) -> str:
    """Monta o código de um test_*.py (inputs estáticos, sem eval/exec)."""
    modulo = spec.func.__module__
    if modulo in ("__main__", "demo"):
        modulo = "demo"
    linhas = [
        _HEADER,
        "import inspect\n",
        "import pytest\n",
        f"import {modulo}  # noqa: F401  (importar popula o registry)\n",
        "from typeprobe.registry import REGISTRY\n\n",
        f"SPEC = REGISTRY[{spec.qualname!r}]\n",
        f"INPUTS = {inputs!r}\n\n",
    ]
    # Um teste por invariante, parametrizado com os inputs estáticos.
    for i, invariant in enumerate(spec.invariants):
        linhas += [
            "@pytest.mark.parametrize('kwargs', INPUTS)\n",
            f"def test_{_safe_name(spec.qualname)}_invariante_{i}_{invariant.__name__.lstrip('_')}(kwargs):\n",
            "    try:\n",
            "        resultado = SPEC.func(**kwargs)\n",
            "    except tuple(SPEC.raises):\n",
            "        pytest.skip('exceção declarada para este input')\n",
            f"    invariante = SPEC.invariants[{i}]\n",
            "    if len(inspect.signature(invariante).parameters) > 1:\n",
            "        assert invariante(resultado, kwargs)\n",
            "    else:\n",
            "        assert invariante(resultado)\n\n",
        ]
    # Um teste por exceção esperada: ela precisa aparecer em algum input.
    for exc_type in spec.raises:
        linhas += [
            f"def test_{_safe_name(spec.qualname)}_levanta_{exc_type.__name__.lower()}():\n",
            "    for kwargs in INPUTS:\n",
            "        try:\n",
            "            SPEC.func(**kwargs)\n",
            f"        except {exc_type.__name__}:\n",
            "            return\n",
            "        except Exception:\n",
            "            pass\n",
            f"    raise AssertionError('{exc_type.__name__} nunca foi levantada')\n\n",
        ]
    return "".join(linhas)


def generate_tests(
    registry: dict[str, TestSpec] | None = None,
    output_dir: str | Path = "tests",
    examples: int = 8,
) -> list[Path]:
    """Gera um test_<qualname>.py por função registrada. Retorna os caminhos."""
    destino = Path(output_dir)
    destino.mkdir(parents=True, exist_ok=True)
    criados: list[Path] = []
    conftest = destino / "conftest.py"
    if not conftest.exists():
        conftest.write_text(_CONFTEST, encoding="utf-8")
        criados.append(conftest)
    for spec in (registry or REGISTRY).values():
        arquivo = destino / f"test_{_safe_name(spec.qualname)}.py"
        arquivo.write_text(_render(spec, sample_inputs(spec, examples)), encoding="utf-8")
        criados.append(arquivo)
    return criados
