"""Interface de linha de comando do gerenciador de tarefas."""

import argparse
import sys

from .db import PRIORIDADES, RepositorioTarefas


def formatar(tarefa) -> str:
    status = "[x]" if tarefa.concluida else "[ ]"
    prazo = f" (prazo: {tarefa.prazo})" if tarefa.prazo else ""
    alerta = " ATRASADA!" if tarefa.atrasada() else ""
    return f"{tarefa.id:>3} {status} [{tarefa.prioridade:^5}] {tarefa.titulo}{prazo}{alerta}"


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tarefas", description="Gerenciador de tarefas no terminal.")
    parser.add_argument("--db", default="tarefas.db", help="arquivo do banco de dados")
    sub = parser.add_subparsers(dest="comando", required=True)

    add = sub.add_parser("add", help="adiciona uma tarefa")
    add.add_argument("titulo")
    add.add_argument("-p", "--prioridade", choices=PRIORIDADES, default="media")
    add.add_argument("--prazo", help="data no formato AAAA-MM-DD")

    lst = sub.add_parser("list", help="lista as tarefas")
    lst.add_argument("--pendentes", action="store_true", help="mostra só as pendentes")

    feito = sub.add_parser("done", help="marca uma tarefa como concluída")
    feito.add_argument("id", type=int)

    rm = sub.add_parser("rm", help="remove uma tarefa")
    rm.add_argument("id", type=int)
    return parser


def main(argv=None) -> int:
    args = criar_parser().parse_args(argv)
    repo = RepositorioTarefas(args.db)
    try:
        if args.comando == "add":
            t = repo.adicionar(args.titulo, args.prioridade, args.prazo)
            print(f"Tarefa criada: {formatar(t)}")
        elif args.comando == "list":
            tarefas = repo.listar(apenas_pendentes=args.pendentes)
            if not tarefas:
                print("Nenhuma tarefa encontrada.")
            for t in tarefas:
                print(formatar(t))
        elif args.comando == "done":
            print(f"Concluída: {formatar(repo.concluir(args.id))}")
        elif args.comando == "rm":
            repo.remover(args.id)
            print(f"Tarefa {args.id} removida.")
    except (ValueError, KeyError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    finally:
        repo.fechar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
