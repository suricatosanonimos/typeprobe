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

## Como o protótipo funciona (passo a passo)

1. **Você decora a função** com um dos 5 decorators
   (`@test_slugify`, `@test_sort`, ...). Nada muda no comportamento
   dela: o decorator só registra metadados num *registry* em memória
   (como gerar inputs, quais invariantes devem valer, quais exceções
   são esperadas) e devolve a função original. Em produção, no-op.

2. **O registro acontece na importação.** O registry vive na memória
   do processo que importou o módulo. O CLI importa
   `examples/demo.py` para popular o registry — por isso uma função
   decorada num arquivo que ninguém importa não é testada. Numa
   versão real, o CLI varreria o projeto inteiro procurando
   decorators, como o pytest faz com `test_*.py`.

3. **Os inputs são gerados automaticamente** a partir de listas de
   exemplos embutidas em cada decorator (ex.: `"Olá Mundo"`,
   `"Açaí & Café!"`, `"Ünïcödé"`), sorteadas/repetidas até completar
   20 casos por função. É por isso que as falhas se repetem na
   saída. Na versão real, quem geraria os inputs seria o Hypothesis,
   com casos aleatórios de verdade.

4. **O runner chama a função com cada input e confere as
   invariantes.** Exceção não declarada = falha; invariante violada
   = falha; exceção declarada precisa acontecer em pelo menos um
   input (cobertura).

## O exemplo do slugify (entenda em 1 minuto)

Em `examples/demo.py` existem **duas versões** da função `slugify`:

- a **correta**, comentada: normaliza acentos, baixa a caixa e troca
  tudo que não é `[a-z0-9]` por hífen;
- a **bugada**, ativa: só faz `text.replace(" ", "-")`.

A bugada nunca dá crash — `"Olá Mundo"` vira `"Olá-Mundo"` e parece
que "funciona". Mas slug de verdade precisa ser minúsculo, ASCII e
sem espaços (senão a URL quebra). Rodando:

```bash
python -m typeprobe.cli run
```

o typeprobe gera os inputs, chama a função bugada e aponta:

```
86/102 passaram, 16 falharam
FALHA slugify input={'text': 'Olá Mundo'} -> invariante _slug_minusculo violada (resultado='Olá-Mundo')
FALHA slugify input={'text': 'Açaí & Café!'} -> invariante _slug_minusculo violada (resultado='Açaí-&-Café!')
```

Ou seja: **você não escreveu teste nenhum** — só decorou a função.
O decorator declarou a regra, a máquina caçou o erro de lógica.
Para ver tudo passar, comente a versão bugada no `demo.py` e
descomente a correta: volta a `102/102 passaram, 0 falharam`.

> ⚠️ **Este é um protótipo didático, não use em produção.**
> A geração de inputs aqui é simples (listas fixas); a versão real
> usaria Hypothesis para gerar casos de verdade.
