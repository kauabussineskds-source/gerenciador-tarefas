# Gerenciador de Tarefas (CLI)

Aplicação de linha de comando em Python para organizar tarefas, com persistência em **SQLite**.

## Funcionalidades
- Adicionar tarefas com prioridade (`baixa`, `media`, `alta`) e prazo
- Listar tarefas ordenadas por status, prioridade e prazo
- Destacar tarefas atrasadas
- Concluir e remover tarefas
- Validação de dados de entrada e tratamento de erros

## Tecnologias
Python 3.10+ · SQLite (`sqlite3`) · `argparse` · `unittest` — sem dependências externas.

## Como usar
```bash
python -m tarefas.cli add "Entregar trabalho de BD" -p alta --prazo 2026-12-15
python -m tarefas.cli add "Ler capítulo 3"
python -m tarefas.cli list
python -m tarefas.cli done 1
python -m tarefas.cli list --pendentes
python -m tarefas.cli rm 2
```

## Testes
```bash
python -m unittest discover -s tests -t .
```

## Estrutura
```
tarefas/
  db.py    # modelo (dataclass) e repositório SQLite
  cli.py   # comandos do terminal
tests/
  test_tarefas.py
```

## Conceitos praticados
Programação orientada a objetos, padrão *Repository*, SQL (CRUD, `ORDER BY` com `CASE`), testes automatizados e CLI.
