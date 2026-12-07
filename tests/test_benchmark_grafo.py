import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from benchmarks.benchmark_grafo import (
    CAMPOS_CSV,
    LIMITE_PARES,
    ErroValidacao,
    arestas,
    construir_por_indice_referencia,
    construir_por_pares,
    estatisticas,
    executar_caso,
    gerar_artistas_sinteticos,
    generos_normalizados,
    main,
    montar_casos,
    resumir,
)
from src.graph.dfs import dfs


ARTISTAS = [
    {"id": "a1", "nome": "A", "generos": ["Rock", "pop "]},
    {"id": "a2", "nome": "B", "generos": ["pop", "rock", "jazz"]},
    {"id": "a3", "nome": "C", "generos": ["jazz"]},
    {"id": "a4", "nome": "D", "generos": ["forró"]},
]


class TestConstrucoes(unittest.TestCase):
    def test_generos_normalizados_sem_repeticao(self):
        self.assertEqual(generos_normalizados({"generos": ["Rock", " rock", "Pop"]}), ["rock", "pop"])

    def test_pares_e_indice_geram_o_mesmo_grafo(self):
        esperado = {("a1", "a2", 2), ("a2", "a3", 1)}

        for construir in (construir_por_pares, construir_por_indice_referencia):
            grafo = construir(ARTISTAS)
            self.assertEqual(grafo.vertices(), ["a1", "a2", "a3", "a4"])
            self.assertEqual(arestas(grafo), esperado)

    def test_estatisticas(self):
        stats = estatisticas(construir_por_pares(ARTISTAS))

        self.assertEqual(stats["vertices"], 4)
        self.assertEqual(stats["arestas"], 2)
        self.assertEqual(stats["grau_max"], 2)
        self.assertEqual(stats["componentes"], 2)
        self.assertEqual(stats["maior_componente"], 3)
        self.assertEqual(stats["isolados"], 1)
        self.assertAlmostEqual(stats["densidade"], 2 * 2 / (4 * 3))


class TestSinteticos(unittest.TestCase):
    def test_reprodutiveis_e_no_formato_dos_reais(self):
        for cenario in ("concentrado", "disperso"):
            a = gerar_artistas_sinteticos(200, cenario, semente=7)
            self.assertEqual(a, gerar_artistas_sinteticos(200, cenario, semente=7))
            self.assertNotEqual(a, gerar_artistas_sinteticos(200, cenario, semente=8))
            self.assertEqual(len({x["id"] for x in a}), 200)
            for artista in a:
                self.assertTrue(1 <= len(artista["generos"]) <= 5)
                self.assertEqual(len(set(artista["generos"])), len(artista["generos"]))

    def test_concentrado_e_mais_denso_que_disperso(self):
        denso = estatisticas(construir_por_pares(gerar_artistas_sinteticos(300, "concentrado", 1)))
        esparso = estatisticas(construir_por_pares(gerar_artistas_sinteticos(300, "disperso", 1)))

        self.assertGreater(denso["densidade"], esparso["densidade"])

    def test_cenario_desconhecido(self):
        with self.assertRaises(ValueError):
            gerar_artistas_sinteticos(10, "outro", 1)


class TestMedicao(unittest.TestCase):
    def construcoes(self):
        return {"pares": construir_por_pares, "indice_invertido": construir_por_indice_referencia}

    def test_ingenua_fica_fora_acima_do_limite(self):
        casos = montar_casos([], [LIMITE_PARES + 1], 1, self.construcoes())

        self.assertTrue(all("pares" not in c["construcoes"] for c in casos))

    def test_executar_caso_registra_medidas(self):
        caso = montar_casos(ARTISTAS, [], 1, self.construcoes())[0]

        linhas = executar_caso(caso, 2, self.construcoes(), {"dfs": dfs})
        medidas = {(l["estrutura"], l["medida"]) for l in linhas}

        self.assertIn(("pares", "construcao_ms"), medidas)
        self.assertIn(("indice_invertido", "construcao_ms"), medidas)
        self.assertIn(("dfs", "percurso_us"), medidas)
        self.assertIn(("grafo", "arestas"), medidas)
        self.assertEqual({l["repeticao"] for l in linhas if l["medida"] == "construcao_ms"}, {1, 2})
        self.assertTrue(all(set(l) == set(CAMPOS_CSV) for l in linhas))
        self.assertTrue(all(r["repeticoes"] in (1, 2) for r in resumir(linhas)))

    def test_construcoes_divergentes_interrompem(self):
        def errada(artistas):
            grafo = construir_por_pares(artistas)
            grafo.adicionar_aresta("a1", "a4", 9)
            return grafo

        caso = montar_casos(ARTISTAS, [], 1, self.construcoes())[0]
        with self.assertRaises(ErroValidacao):
            executar_caso(caso, 2, {"pares": construir_por_pares, "indice_invertido": errada}, {"dfs": dfs})


class TestMain(unittest.TestCase):
    def test_gera_csv_resumo_entradas_e_ambiente(self):
        with tempfile.TemporaryDirectory() as pasta:
            dados = Path(pasta) / "artistas.json"
            dados.write_text(json.dumps(ARTISTAS), encoding="utf-8")
            saida = Path(pasta) / "resultados_teste.csv"

            with contextlib.redirect_stdout(io.StringIO()):
                codigo = main(["--dados", str(dados), "--repeticoes", "2",
                               "--tamanhos-sinteticos", "30", "--saida", str(saida)])

            self.assertEqual(codigo, 0)
            with open(saida, encoding="utf-8") as f:
                self.assertEqual(csv.DictReader(f).fieldnames, CAMPOS_CSV)
            resumo = (Path(pasta) / "resumo_teste.md").read_text(encoding="utf-8")
            self.assertIn("Construção do grafo", resumo)
            self.assertEqual(len(json.loads((Path(pasta) / "entradas_teste.json").read_text())), 3)
            ambiente = json.loads((Path(pasta) / "ambiente_teste.json").read_text())
            self.assertIn("benchmark_grafo", ambiente["comando"])

    def test_arquivo_inexistente_devolve_erro(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["--dados", "/nao/existe.json", "--saida", "/tmp/x.csv"]), 1)


if __name__ == "__main__":
    unittest.main()
