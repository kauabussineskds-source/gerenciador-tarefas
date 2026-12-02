import unittest
from datetime import date

from tarefas.db import RepositorioTarefas, Tarefa


class TestRepositorio(unittest.TestCase):
    def setUp(self):
        self.repo = RepositorioTarefas(":memory:")

    def tearDown(self):
        self.repo.fechar()

    def test_adicionar_e_buscar(self):
        t = self.repo.adicionar("Estudar Python", "alta", "2030-01-10")
        self.assertEqual(self.repo.buscar(t.id).titulo, "Estudar Python")
        self.assertFalse(t.concluida)

    def test_titulo_vazio_gera_erro(self):
        with self.assertRaises(ValueError):
            self.repo.adicionar("   ")

    def test_prioridade_invalida(self):
        with self.assertRaises(ValueError):
            self.repo.adicionar("X", "urgente")

    def test_prazo_invalido(self):
        with self.assertRaises(ValueError):
            self.repo.adicionar("X", prazo="10/01/2030")

    def test_ordena_por_prioridade(self):
        self.repo.adicionar("baixa", "baixa")
        self.repo.adicionar("alta", "alta")
        self.repo.adicionar("media", "media")
        self.assertEqual([t.titulo for t in self.repo.listar()], ["alta", "media", "baixa"])

    def test_concluir_e_filtrar_pendentes(self):
        a = self.repo.adicionar("A")
        self.repo.adicionar("B")
        self.repo.concluir(a.id)
        self.assertEqual([t.titulo for t in self.repo.listar(apenas_pendentes=True)], ["B"])

    def test_remover_inexistente(self):
        with self.assertRaises(KeyError):
            self.repo.remover(99)

    def test_atrasada(self):
        t = Tarefa(1, "X", "media", "2020-01-01", False)
        self.assertTrue(t.atrasada(hoje=date(2021, 1, 1)))
        t.concluida = True
        self.assertFalse(t.atrasada(hoje=date(2021, 1, 1)))


if __name__ == "__main__":
    unittest.main()
