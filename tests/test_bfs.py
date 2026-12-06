import unittest

from src.graph.api import construir_grafo
from src.graph.bfs import bfs, caminho_mais_curto
from src.graph.grafo import Grafo
from src.search.busca import carregar_dados


def montar(arestas, isolados=()):
    grafo = Grafo()
    for u, v in arestas:
        grafo.adicionar_aresta(u, v, 1)
    for v in isolados:
        grafo.adicionar_vertice(v)
    return grafo


class TestBFS(unittest.TestCase):
    def setUp(self):
        # Componente 1: a-b-c-d em linha, com atalho a-e-d (ciclo a-b-c-d-e).
        # Componente 2: x-y. Vértice isolado: z.
        self.grafo = montar(
            [("a", "b"), ("b", "c"), ("c", "d"), ("a", "e"), ("e", "d"), ("x", "y")],
            isolados=("z",),
        )

    def test_distancias_no_componente(self):
        self.assertEqual(
            bfs(self.grafo, "a"),
            {"a": 0, "b": 1, "e": 1, "c": 2, "d": 2},
        )

    def test_nao_alcanca_outros_componentes(self):
        self.assertEqual(bfs(self.grafo, "x"), {"x": 0, "y": 1})

    def test_vertice_isolado(self):
        self.assertEqual(bfs(self.grafo, "z"), {"z": 0})

    def test_ciclo_nao_entra_em_laco(self):
        grafo = montar([("a", "b"), ("b", "c"), ("c", "a")])
        self.assertEqual(bfs(grafo, "a"), {"a": 0, "b": 1, "c": 1})

    def test_ignora_pesos(self):
        grafo = Grafo()
        grafo.adicionar_aresta("a", "b", 10)
        grafo.adicionar_aresta("b", "c", 10)
        grafo.adicionar_aresta("a", "c", 1)
        self.assertEqual(bfs(grafo, "a")["c"], 1)

    def test_origem_inexistente_levanta_key_error(self):
        with self.assertRaises(KeyError):
            bfs(self.grafo, "nao_existe")


class TestCaminhoMaisCurto(unittest.TestCase):
    def setUp(self):
        self.grafo = montar(
            [("a", "b"), ("b", "c"), ("c", "d"), ("a", "e"), ("e", "d"), ("x", "y")],
            isolados=("z",),
        )

    def test_usa_o_atalho(self):
        self.assertEqual(caminho_mais_curto(self.grafo, "a", "d"), ["a", "e", "d"])

    def test_caminho_e_reversivel_em_tamanho(self):
        ida = caminho_mais_curto(self.grafo, "b", "d")
        volta = caminho_mais_curto(self.grafo, "d", "b")
        self.assertEqual(len(ida), 3)
        self.assertEqual(len(volta), 3)

    def test_vizinho_direto(self):
        self.assertEqual(caminho_mais_curto(self.grafo, "x", "y"), ["x", "y"])

    def test_origem_igual_destino(self):
        self.assertEqual(caminho_mais_curto(self.grafo, "a", "a"), ["a"])
        self.assertEqual(caminho_mais_curto(self.grafo, "z", "z"), ["z"])

    def test_inalcancavel_devolve_lista_vazia(self):
        self.assertEqual(caminho_mais_curto(self.grafo, "a", "x"), [])
        self.assertEqual(caminho_mais_curto(self.grafo, "a", "z"), [])
        self.assertEqual(caminho_mais_curto(self.grafo, "z", "a"), [])

    def test_vertice_inexistente_levanta_key_error(self):
        with self.assertRaises(KeyError):
            caminho_mais_curto(self.grafo, "nao_existe", "a")
        with self.assertRaises(KeyError):
            caminho_mais_curto(self.grafo, "a", "nao_existe")


class TestDadosReais(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grafo = construir_grafo(carregar_dados())
        cls.origem = cls.grafo.vertices()[0]
        cls.distancias = bfs(cls.grafo, cls.origem)

    def test_distancias_respeitam_as_arestas(self):
        # Em um BFS, vizinhos alcançados diferem em no máximo 1 salto.
        for v, d in self.distancias.items():
            for u in self.grafo.vizinhos(v):
                self.assertIn(u, self.distancias)
                self.assertLessEqual(abs(self.distancias[u] - d), 1)

    def test_caminho_tem_tamanho_da_distancia_e_usa_arestas(self):
        for destino, distancia in list(self.distancias.items())[:50]:
            with self.subTest(destino=destino):
                caminho = caminho_mais_curto(self.grafo, self.origem, destino)
                self.assertEqual(len(caminho), distancia + 1)
                self.assertEqual(caminho[0], self.origem)
                self.assertEqual(caminho[-1], destino)
                for u, v in zip(caminho, caminho[1:]):
                    self.assertIn(v, self.grafo.vizinhos(u))


if __name__ == "__main__":
    unittest.main()
