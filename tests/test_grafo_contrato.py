"""Contrato do T4 com os dados reais: construção, BFS e DFS concordam com referências ingênuas."""

import unittest

from benchmarks.benchmark_grafo import arestas, construir_por_pares, generos_normalizados
from src.graph.dfs import componentes_conexos, dfs
from src.search.busca import carregar_dados

try:
    from src.graph.api import construir_grafo
except ImportError:
    construir_grafo = None

try:
    from src.graph.bfs import bfs, caminho_mais_curto
except ImportError:
    bfs = caminho_mais_curto = None


def distancias_por_relaxamento(artistas, origem):
    """Referência sem Grafo nem fila: relaxa dist[v] = min(dist[u] + 1) até estabilizar."""
    generos = {a["id"]: set(generos_normalizados(a)) for a in artistas}
    adjacencia = {
        u: [v for v in generos if v != u and generos[u] & generos[v]]
        for u in generos
    }
    dist = {origem: 0}
    mudou = True
    while mudou:
        mudou = False
        for u, vizinhos in adjacencia.items():
            if u not in dist:
                continue
            for v in vizinhos:
                if dist.get(v, float("inf")) > dist[u] + 1:
                    dist[v] = dist[u] + 1
                    mudou = True
    return dist


class TestContratoGrafoReal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artistas = carregar_dados("data/processed/artistas.json")
        cls.ingenuo = construir_por_pares(cls.artistas)
        cls.ids = [a["id"] for a in cls.artistas]

    def test_todo_artista_vira_vertice_na_ordem_do_json(self):
        self.assertEqual(self.ingenuo.vertices(), self.ids)

    def test_pesos_simetricos_e_iguais_aos_generos_em_comum(self):
        generos = {a["id"]: set(generos_normalizados(a)) for a in self.artistas}
        for u in self.ids:
            for v, peso in self.ingenuo.vizinhos(u).items():
                self.assertEqual(self.ingenuo.vizinhos(v)[u], peso)
                self.assertEqual(peso, len(generos[u] & generos[v]))

    @unittest.skipUnless(construir_grafo, "src/graph/api.py ainda não foi integrado")
    def test_construir_grafo_igual_a_construcao_ingenua(self):
        grafo = construir_grafo(self.artistas)

        self.assertEqual(grafo.vertices(), self.ids)
        self.assertEqual(grafo.num_arestas(), self.ingenuo.num_arestas())
        self.assertEqual(arestas(grafo), arestas(self.ingenuo))

    def test_componentes_cobrem_cada_vertice_uma_vez(self):
        componentes = componentes_conexos(self.ingenuo)
        todos = [v for c in componentes for v in c]

        self.assertCountEqual(todos, self.ids)
        self.assertEqual(len(todos), len(set(todos)))
        self.assertEqual([len(c) for c in componentes],
                         sorted((len(c) for c in componentes), reverse=True))

    def test_dfs_de_qualquer_vertice_alcanca_o_proprio_componente(self):
        for componente in componentes_conexos(self.ingenuo):
            esperado = set(componente)
            for origem in componente[:: max(1, len(componente) // 10)]:
                self.assertEqual(set(dfs(self.ingenuo, origem)), esperado)

    def test_componentes_iguais_a_referencia_por_relaxamento(self):
        maior = componentes_conexos(self.ingenuo)[0]
        alcancaveis = distancias_por_relaxamento(self.artistas, maior[0])

        self.assertEqual(set(alcancaveis), set(maior))

    @unittest.skipUnless(bfs, "src/graph/bfs.py ainda não foi integrado")
    def test_distancias_da_bfs_iguais_a_referencia(self):
        for origem in self.ids[::50]:
            self.assertEqual(bfs(self.ingenuo, origem),
                             distancias_por_relaxamento(self.artistas, origem))

    @unittest.skipUnless(bfs, "src/graph/bfs.py ainda não foi integrado")
    def test_bfs_alcanca_exatamente_o_componente(self):
        for componente in componentes_conexos(self.ingenuo):
            self.assertEqual(set(bfs(self.ingenuo, componente[0])), set(componente))

    @unittest.skipUnless(caminho_mais_curto, "src/graph/bfs.py ainda não foi integrado")
    def test_caminho_mais_curto_valido_e_minimo(self):
        componentes = componentes_conexos(self.ingenuo)
        origem = componentes[0][0]
        dist = distancias_por_relaxamento(self.artistas, origem)

        for destino in self.ids[::25]:
            caminho = caminho_mais_curto(self.ingenuo, origem, destino)
            if destino not in dist:
                self.assertEqual(caminho, [])
                continue
            self.assertEqual(caminho[0], origem)
            self.assertEqual(caminho[-1], destino)
            self.assertEqual(len(caminho) - 1, dist[destino])
            for u, v in zip(caminho, caminho[1:]):
                self.assertIn(v, self.ingenuo.vizinhos(u))


if __name__ == "__main__":
    unittest.main()
