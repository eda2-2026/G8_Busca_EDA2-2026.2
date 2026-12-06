import unittest

from src.graph.api import artista_por_nome, construir_grafo, generos_em_comum
from src.search.busca import carregar_dados


class TestConstruirGrafo(unittest.TestCase):
    def setUp(self):
        self.artistas = [
            {"id": "a", "nome": "Queen", "generos": ["rock", "hard rock"]},
            {"id": "b", "nome": "AC/DC", "generos": ["Hard Rock ", "ROCK"]},
            {"id": "c", "nome": "Beatles", "generos": ["rock", "pop"]},
            {"id": "d", "nome": "Cartola", "generos": ["samba"]},
            {"id": "e", "nome": "Anitta", "generos": ["pop", "funk"]},
        ]

    def test_lista_vazia_devolve_grafo_vazio(self):
        grafo = construir_grafo([])
        self.assertEqual(grafo.num_vertices(), 0)
        self.assertEqual(grafo.num_arestas(), 0)

    def test_todo_artista_vira_vertice_na_ordem(self):
        grafo = construir_grafo(self.artistas)
        self.assertEqual(grafo.vertices(), ["a", "b", "c", "d", "e"])

    def test_vertice_isolado(self):
        grafo = construir_grafo(self.artistas)
        self.assertEqual(grafo.vizinhos("d"), {})

    def test_peso_e_numero_de_generos_em_comum_normalizados(self):
        grafo = construir_grafo(self.artistas)
        self.assertEqual(grafo.vizinhos("a"), {"b": 2, "c": 1})
        self.assertEqual(grafo.vizinhos("b"), {"a": 2, "c": 1})
        self.assertEqual(grafo.vizinhos("c"), {"a": 1, "b": 1, "e": 1})
        self.assertEqual(grafo.vizinhos("e"), {"c": 1})
        self.assertEqual(grafo.num_arestas(), 4)

    def test_genero_repetido_no_mesmo_artista_conta_uma_vez(self):
        artistas = [
            {"id": "a", "nome": "A", "generos": ["rock", " Rock"]},
            {"id": "b", "nome": "B", "generos": ["rock"]},
        ]
        grafo = construir_grafo(artistas)
        self.assertEqual(grafo.vizinhos("a"), {"b": 1})

    def test_nao_altera_entrada(self):
        copia = [dict(a, generos=list(a["generos"])) for a in self.artistas]
        construir_grafo(self.artistas)
        self.assertEqual(self.artistas, copia)


class TestArtistaPorNome(unittest.TestCase):
    def setUp(self):
        self.artistas = [
            {"id": "a", "nome": "Queen", "generos": ["rock"]},
            {"id": "b", "nome": "5LOVER", "generos": ["pop"]},
        ]

    def test_ignora_maiusculas_e_espacos(self):
        for nome in ("queen", "QUEEN", "  Queen "):
            with self.subTest(nome=nome):
                self.assertEqual(artista_por_nome(self.artistas, nome)["id"], "a")
        self.assertEqual(artista_por_nome(self.artistas, "5lover")["id"], "b")

    def test_inexistente_devolve_none(self):
        self.assertIsNone(artista_por_nome(self.artistas, "xyz"))
        self.assertIsNone(artista_por_nome(self.artistas, "Que"))
        self.assertIsNone(artista_por_nome([], "Queen"))


class TestGenerosEmComum(unittest.TestCase):
    def test_normaliza_e_segue_ordem_do_primeiro(self):
        a = {"id": "a", "nome": "A", "generos": ["Pop", "rock ", "samba", "rock"]}
        b = {"id": "b", "nome": "B", "generos": ["ROCK", "pop", "funk"]}
        self.assertEqual(generos_em_comum(a, b), ["pop", "rock"])
        self.assertEqual(generos_em_comum(b, a), ["rock", "pop"])

    def test_sem_generos_em_comum(self):
        a = {"id": "a", "nome": "A", "generos": ["rock"]}
        b = {"id": "b", "nome": "B", "generos": ["samba"]}
        self.assertEqual(generos_em_comum(a, b), [])


class TestDadosReais(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artistas = carregar_dados()
        cls.grafo = construir_grafo(cls.artistas)

    def test_553_vertices(self):
        self.assertEqual(self.grafo.num_vertices(), 553)
        self.assertEqual(
            self.grafo.vertices(), [a["id"] for a in self.artistas]
        )

    def test_pesos_simetricos_e_sem_lacos(self):
        for v in self.grafo.vertices():
            vizinhos = self.grafo.vizinhos(v)
            self.assertNotIn(v, vizinhos)
            for u, peso in vizinhos.items():
                self.assertEqual(self.grafo.vizinhos(u)[v], peso)

    def test_soma_dos_graus_e_o_dobro_das_arestas(self):
        soma = sum(self.grafo.grau(v) for v in self.grafo.vertices())
        self.assertEqual(soma, 2 * self.grafo.num_arestas())

    def test_peso_igual_a_intersecao_dos_generos(self):
        generos = {
            a["id"]: {g.strip().lower() for g in a["generos"]}
            for a in self.artistas
        }
        for v in self.grafo.vertices():
            for u, peso in self.grafo.vizinhos(v).items():
                self.assertEqual(peso, len(generos[v] & generos[u]))

    def test_artistas_reais_por_nome(self):
        for nome in ("3030", "5lover"):
            with self.subTest(nome=nome):
                artista = artista_por_nome(self.artistas, nome)
                self.assertIsNotNone(artista)
                self.assertTrue(self.grafo.tem_vertice(artista["id"]))


if __name__ == "__main__":
    unittest.main()
