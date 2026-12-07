import unittest

from src.graph.dfs import componentes_conexos, dfs


class GrafoFalso:
    """Grafo mínimo com o mesmo contrato do Grafo (vizinhos e vertices)."""

    def __init__(self, vertices, arestas):
        self._adj = {v: {} for v in vertices}
        for u, v in arestas:
            self._adj[u][v] = 1
            self._adj[v][u] = 1

    def vizinhos(self, v):
        return self._adj[v]

    def vertices(self):
        return list(self._adj)


class TestDFS(unittest.TestCase):
    def test_vertice_isolado_visita_so_ele(self):
        grafo = GrafoFalso(["a"], [])

        self.assertEqual(dfs(grafo, "a"), ["a"])

    def test_ordem_segue_a_ordem_de_insercao_dos_vizinhos(self):
        #   a - b - d
        #   |
        #   c - e
        grafo = GrafoFalso("abcde", [("a", "b"), ("a", "c"), ("b", "d"), ("c", "e")])

        self.assertEqual(dfs(grafo, "a"), ["a", "b", "d", "c", "e"])

    def test_ciclo_nao_repete_vertices(self):
        grafo = GrafoFalso("abcd", [("a", "b"), ("b", "c"), ("c", "d"), ("d", "a")])

        self.assertEqual(dfs(grafo, "a"), ["a", "b", "c", "d"])

    def test_mesma_ordem_que_a_dfs_recursiva(self):
        grafo = GrafoFalso("abcdef", [
            ("a", "b"), ("a", "c"), ("b", "c"), ("c", "d"),
            ("b", "e"), ("e", "f"), ("d", "f"),
        ])

        def recursiva(v, visitados):
            visitados.append(v)
            for w in grafo.vizinhos(v):
                if w not in visitados:
                    recursiva(w, visitados)
            return visitados

        self.assertEqual(dfs(grafo, "a"), recursiva("a", []))

    def test_nao_atravessa_para_outro_componente(self):
        grafo = GrafoFalso("abxy", [("a", "b"), ("x", "y")])

        self.assertEqual(dfs(grafo, "x"), ["x", "y"])

    def test_origem_inexistente_levanta_keyerror(self):
        grafo = GrafoFalso("a", [])

        with self.assertRaises(KeyError):
            dfs(grafo, "z")

    def test_caminho_longo_nao_estoura_recursao(self):
        n = 5000
        vertices = list(range(n))
        grafo = GrafoFalso(vertices, [(i, i + 1) for i in range(n - 1)])

        self.assertEqual(dfs(grafo, 0), vertices)


class TestComponentesConexos(unittest.TestCase):
    def test_grafo_vazio(self):
        self.assertEqual(componentes_conexos(GrafoFalso([], [])), [])

    def test_componentes_em_ordem_decrescente_de_tamanho(self):
        grafo = GrafoFalso("zabcxy", [("a", "b"), ("b", "c"), ("x", "y")])

        self.assertEqual(
            componentes_conexos(grafo),
            [["a", "b", "c"], ["x", "y"], ["z"]],
        )

    def test_empate_mantem_ordem_do_primeiro_vertice(self):
        grafo = GrafoFalso("pqab", [("p", "q"), ("a", "b")])

        self.assertEqual(componentes_conexos(grafo), [["p", "q"], ["a", "b"]])

    def test_cada_vertice_aparece_uma_unica_vez(self):
        grafo = GrafoFalso("abcdefg", [("a", "b"), ("c", "d"), ("d", "e"), ("e", "c")])

        todos = [v for comp in componentes_conexos(grafo) for v in comp]

        self.assertCountEqual(todos, list("abcdefg"))
        self.assertEqual(len(todos), len(set(todos)))


if __name__ == "__main__":
    unittest.main()
