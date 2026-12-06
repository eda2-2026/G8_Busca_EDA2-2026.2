import unittest

from src.graph.grafo import Grafo


class TestGrafo(unittest.TestCase):
    def setUp(self):
        self.grafo = Grafo()

    def test_grafo_vazio(self):
        self.assertEqual(self.grafo.num_vertices(), 0)
        self.assertEqual(self.grafo.num_arestas(), 0)
        self.assertEqual(self.grafo.vertices(), [])

    def test_adicionar_vertice(self):
        self.grafo.adicionar_vertice("a")
        self.assertTrue(self.grafo.tem_vertice("a"))
        self.assertFalse(self.grafo.tem_vertice("b"))
        self.assertEqual(self.grafo.vizinhos("a"), {})
        self.assertEqual(self.grafo.grau("a"), 0)

    def test_vertice_repetido_nao_apaga_arestas(self):
        self.grafo.adicionar_aresta("a", "b", 2)
        self.grafo.adicionar_vertice("a")
        self.assertEqual(self.grafo.num_vertices(), 2)
        self.assertEqual(self.grafo.vizinhos("a"), {"b": 2})

    def test_vertices_na_ordem_de_insercao(self):
        for v in ("c", "a", "b"):
            self.grafo.adicionar_vertice(v)
        self.grafo.adicionar_aresta("d", "a", 1)
        self.assertEqual(self.grafo.vertices(), ["c", "a", "b", "d"])

    def test_aresta_e_simetrica_e_ponderada(self):
        self.grafo.adicionar_aresta("a", "b", 3)
        self.assertEqual(self.grafo.vizinhos("a"), {"b": 3})
        self.assertEqual(self.grafo.vizinhos("b"), {"a": 3})
        self.assertEqual(self.grafo.num_arestas(), 1)

    def test_aresta_cria_vertices_ausentes(self):
        self.grafo.adicionar_aresta("a", "b", 1)
        self.assertTrue(self.grafo.tem_vertice("a"))
        self.assertTrue(self.grafo.tem_vertice("b"))
        self.assertEqual(self.grafo.num_vertices(), 2)

    def test_ignora_lacos(self):
        self.grafo.adicionar_aresta("a", "a", 5)
        self.assertEqual(self.grafo.vizinhos("a"), {})
        self.assertEqual(self.grafo.num_arestas(), 0)
        self.assertEqual(self.grafo.grau("a"), 0)

    def test_aresta_repetida_atualiza_peso_sem_duplicar(self):
        self.grafo.adicionar_aresta("a", "b", 1)
        self.grafo.adicionar_aresta("b", "a", 4)
        self.assertEqual(self.grafo.num_arestas(), 1)
        self.assertEqual(self.grafo.vizinhos("a"), {"b": 4})
        self.assertEqual(self.grafo.vizinhos("b"), {"a": 4})

    def test_grau_e_num_arestas(self):
        self.grafo.adicionar_aresta("a", "b", 1)
        self.grafo.adicionar_aresta("a", "c", 2)
        self.grafo.adicionar_aresta("b", "c", 1)
        self.grafo.adicionar_vertice("d")
        self.assertEqual(self.grafo.grau("a"), 2)
        self.assertEqual(self.grafo.grau("d"), 0)
        self.assertEqual(self.grafo.num_arestas(), 3)
        self.assertEqual(self.grafo.num_vertices(), 4)

    def test_vizinhos_na_ordem_de_insercao(self):
        self.grafo.adicionar_aresta("a", "c", 1)
        self.grafo.adicionar_aresta("a", "b", 1)
        self.assertEqual(list(self.grafo.vizinhos("a")), ["c", "b"])

    def test_vertice_inexistente_levanta_key_error(self):
        with self.assertRaises(KeyError):
            self.grafo.vizinhos("x")
        with self.assertRaises(KeyError):
            self.grafo.grau("x")

    def test_vizinhos_devolve_copia(self):
        self.grafo.adicionar_aresta("a", "b", 1)
        self.grafo.vizinhos("a")["z"] = 9
        self.assertEqual(self.grafo.vizinhos("a"), {"b": 1})
        self.assertFalse(self.grafo.tem_vertice("z"))


if __name__ == "__main__":
    unittest.main()
