"""Camada de acesso a dados do gerenciador de tarefas (SQLite)."""

import sqlite3
from dataclasses import dataclass
from datetime import date
from typing import Optional

PRIORIDADES = ("baixa", "media", "alta")


@dataclass
class Tarefa:
    id: int
    titulo: str
    prioridade: str
    prazo: Optional[str]
    concluida: bool

    def atrasada(self, hoje: Optional[date] = None) -> bool:
        """Retorna True se a tarefa tem prazo vencido e ainda não foi concluída."""
        if self.concluida or not self.prazo:
            return False
        hoje = hoje or date.today()
        return date.fromisoformat(self.prazo) < hoje


class RepositorioTarefas:
    def __init__(self, caminho: str = "tarefas.db"):
        self.conn = sqlite3.connect(caminho)
        self.conn.row_factory = sqlite3.Row
        self._criar_tabela()

    def _criar_tabela(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tarefas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                prioridade TEXT NOT NULL DEFAULT 'media',
                prazo TEXT,
                concluida INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        self.conn.commit()

    @staticmethod
    def _para_tarefa(linha: sqlite3.Row) -> Tarefa:
        return Tarefa(
            id=linha["id"],
            titulo=linha["titulo"],
            prioridade=linha["prioridade"],
            prazo=linha["prazo"],
            concluida=bool(linha["concluida"]),
        )

    def adicionar(self, titulo: str, prioridade: str = "media", prazo: Optional[str] = None) -> Tarefa:
        titulo = titulo.strip()
        if not titulo:
            raise ValueError("O título não pode ser vazio.")
        if prioridade not in PRIORIDADES:
            raise ValueError(f"Prioridade inválida. Use: {', '.join(PRIORIDADES)}.")
        if prazo:
            date.fromisoformat(prazo)  # valida o formato AAAA-MM-DD
        cursor = self.conn.execute(
            "INSERT INTO tarefas (titulo, prioridade, prazo) VALUES (?, ?, ?)",
            (titulo, prioridade, prazo),
        )
        self.conn.commit()
        return self.buscar(cursor.lastrowid)

    def buscar(self, tarefa_id: int) -> Tarefa:
        linha = self.conn.execute("SELECT * FROM tarefas WHERE id = ?", (tarefa_id,)).fetchone()
        if linha is None:
            raise KeyError(f"Tarefa {tarefa_id} não encontrada.")
        return self._para_tarefa(linha)

    def listar(self, apenas_pendentes: bool = False) -> list[Tarefa]:
        sql = "SELECT * FROM tarefas"
        if apenas_pendentes:
            sql += " WHERE concluida = 0"
        sql += """ ORDER BY concluida,
                   CASE prioridade WHEN 'alta' THEN 0 WHEN 'media' THEN 1 ELSE 2 END,
                   prazo IS NULL, prazo"""
        return [self._para_tarefa(l) for l in self.conn.execute(sql)]

    def concluir(self, tarefa_id: int) -> Tarefa:
        self.buscar(tarefa_id)
        self.conn.execute("UPDATE tarefas SET concluida = 1 WHERE id = ?", (tarefa_id,))
        self.conn.commit()
        return self.buscar(tarefa_id)

    def remover(self, tarefa_id: int) -> None:
        self.buscar(tarefa_id)
        self.conn.execute("DELETE FROM tarefas WHERE id = ?", (tarefa_id,))
        self.conn.commit()

    def fechar(self) -> None:
        self.conn.close()
