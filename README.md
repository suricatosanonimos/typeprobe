# typeprobe (protótipo)

Protótipo didático de uma ideia: **testar funções Python a partir de
type hints + decorators**, sem escrever os testes na mão.

O decorator **não testa nada**: ele só registra a função e seus
metadados (como gerar inputs, quais invariantes devem valer, quais
exceções são esperadas) num *registry* em memória e devolve a função
original, intacta. Em produção, é um **no-op**.

A partir do registry, existem duas soluções:

## As duas soluções

### 1. Modo direto — `typeprobe run`
O CLI varre o registry, gera inputs, executa as funções e confere as
invariantes na hora. Nada é escrito em disco.

### 2. Modo gerado — `typeprobe generate_tests`
O CLI lê o registry e **gera arquivos `test_*.py` versionáveis**, que
você roda com `pytest` normalmente, revisa no PR e mantém no repo.

## Como rodar o exemplo

```bash
python examples/demo.py                  # mostra o registry populado
python -m typeprobe.cli list             # lista as funções registradas
python -m typeprobe.cli run              # solução 1: testa direto
python -m typeprobe.cli generate_tests   # solução 2: gera tests/test_*.py
pytest tests/                            # roda os testes gerados
```

Zero dependências externas (só stdlib; o pytest é só para rodar os
testes gerados). Roda em qualquer lugar, inclusive Termux/VSCodroid.

## run vs generate_tests

| | `run` (direto) | `generate_tests` (gerado) |
|---|---|---|
| Onde o teste vive | só na execução | arquivo `test_*.py` no repo |
| Revisão em PR | não dá | dá, é código versionado |
| CI | precisa do CLI | pytest comum |
| Atrito para começar | mínimo | gera arquivos para manter |
| Risco | registry divergir do código | arquivo gerado ficar desatualizado |

## Os 5 decorators do exemplo

`@test_user_creation`, `@test_email_validation`, `@test_slugify`,
`@test_sort` e `@test_crud` — veja `examples/demo.py`.

> ⚠️ **Este é um protótipo didático, não use em produção.**
> A geração de inputs aqui é simples (listas fixas); a versão real
> usaria Hypothesis para gerar casos de verdade.
