import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.tree.api import INDICES


RAIZ = Path(__file__).resolve().parents[1]


class BaseCLI(unittest.TestCase):
    artistas = [
        {"id": "a", "nome": "Queen", "generos": ["rock"]},
        {"id": "b", "nome": "Rock", "generos": ["rock"]},
    ]

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)

        self.dados = Path(self.pasta.name) / "artistas.json"
        self.dados.write_text(
            json.dumps(self.artistas),
            encoding="utf-8",
        )

    def executar(self, *argumentos):
        return subprocess.run(
            [
                sys.executable,
                str(RAIZ / "main.py"),
                "--dados",
                str(self.dados),
                *argumentos,
            ],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )


class TestCLI(BaseCLI):
    def test_ordena_antes_de_aplicar_limite(self):
        for busca in ("sequencial", "binaria"):
            with self.subTest(busca=busca):
                resultado = self.executar(
                    "--termo", "rock",
                    "--busca", busca,
                    "--limite", "1",
                )

                self.assertEqual(
                    resultado.returncode, 0, resultado.stderr
                )
                self.assertIn("Total encontrado: 2", resultado.stdout)
                self.assertIn("1. Rock | Score: 100", resultado.stdout)
                self.assertNotIn("Queen", resultado.stdout)

    def test_termo_inexistente(self):
        resultado = self.executar("--termo", "xyz_inexistente")

        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Nenhum artista encontrado.", resultado.stdout)

    def test_consulta_vazia_lista_todos(self):
        resultado = self.executar("--termo", "")

        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Total encontrado: 2", resultado.stdout)
        self.assertIn("1. Queen | Score: 0", resultado.stdout)
        self.assertIn("2. Rock | Score: 0", resultado.stdout)

    def test_rejeita_limites_invalidos(self):
        for limite in ("0", "-1", "abc"):
            with self.subTest(limite=limite):
                resultado = self.executar("--limite", limite)
                self.assertNotEqual(resultado.returncode, 0)

    def test_rejeita_busca_invalida(self):
        resultado = self.executar("--busca", "invalida")
        self.assertNotEqual(resultado.returncode, 0)

    def test_merge_e_o_padrao(self):
        resultado = self.executar("--termo", "rock")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Ordenação: Merge Sort", resultado.stdout)

    def test_seleciona_algoritmos_e_preserva_empates(self):
        artistas = [
            {"id": "a", "nome": "Queen", "generos": ["rock"]},
            {"id": "b", "nome": "Rock", "generos": ["rock"]},
            {"id": "c", "nome": "Outra Banda", "generos": ["rock"]},
        ]
        self.dados.write_text(json.dumps(artistas), encoding="utf-8")

        for busca in ("sequencial", "binaria"):
            saidas = []
            for algoritmo in ("insertion", "merge"):
                with self.subTest(busca=busca, algoritmo=algoritmo):
                    resultado = self.executar(
                        "--termo", "rock", "--busca", busca,
                        "--algoritmo", algoritmo,
                    )
                    self.assertEqual(resultado.returncode, 0, resultado.stderr)
                    self.assertIn(
                        f"Ordenação: {algoritmo.title()} Sort", resultado.stdout
                    )
                    linhas = resultado.stdout.splitlines()[1:]
                    saidas.append(linhas)
                    self.assertIn("1. Rock | Score: 100", linhas[1])
                    self.assertIn("2. Queen | Score: 40", linhas[2])
                    self.assertIn("3. Outra Banda | Score: 40", linhas[3])
            self.assertEqual(saidas[0], saidas[1])

    def test_rejeita_algoritmo_invalido(self):
        resultado = self.executar("--algoritmo", "invalido", "--termo", "")
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn("--algoritmo", resultado.stderr)

    def test_arquivo_inexistente(self):
        self.dados.unlink()

        resultado = self.executar()

        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn(
            "Não foi possível carregar os dados",
            resultado.stderr,
        )

    def test_json_invalido(self):
        self.dados.write_text("{invalido", encoding="utf-8")

        resultado = self.executar()

        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn(
            "Não foi possível carregar os dados",
            resultado.stderr,
        )

    def test_buscas_por_arvore_iguais_a_binaria(self):
        binaria = self.executar("--termo", "rock", "--busca", "binaria")
        self.assertEqual(binaria.returncode, 0, binaria.stderr)

        for busca in ("bst", "avl"):
            with self.subTest(busca=busca):
                resultado = self.executar("--termo", "rock", "--busca", busca)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                linhas = resultado.stdout.splitlines()
                self.assertTrue(linhas[0].startswith(f"Busca: {busca} |"))
                self.assertEqual(linhas[1:], binaria.stdout.splitlines()[1:])

    @unittest.skipIf("trie" in INDICES, "Trie já registrada")
    def test_prefixo_sem_trie_sai_com_erro_limpo(self):
        resultado = self.executar("--termo", "ro", "--busca", "prefixo")
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn("Busca por prefixo requer a Trie.", resultado.stderr)
        self.assertNotIn("Traceback", resultado.stderr)

    @unittest.skipUnless("trie" in INDICES, "Trie ainda não registrada")
    def test_buscas_com_trie(self):
        for busca, termo in (("prefixo", "ro"), ("trie", "rock")):
            with self.subTest(busca=busca):
                resultado = self.executar("--termo", termo, "--busca", busca)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                self.assertIn(f"Busca: {busca} |", resultado.stdout)


class TestCLIGrafo(BaseCLI):
    artistas = [
        {"id": "a", "nome": "Queen", "generos": ["rock", "hard rock"]},
        {"id": "b", "nome": "AC/DC", "generos": ["Hard Rock", "rock"]},
        {"id": "c", "nome": "Beatles", "generos": ["rock", "pop"]},
        {"id": "d", "nome": "Anitta", "generos": ["pop", "funk"]},
        {"id": "e", "nome": "Cartola", "generos": ["samba"]},
    ]

    def linhas(self, *argumentos):
        resultado = self.executar(*argumentos)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        return resultado.stdout.splitlines()

    def test_relacionados_mostra_generos_em_comum(self):
        linhas = self.linhas("--relacionados", "queen")
        self.assertEqual(linhas[0], "Relacionados a Queen | Profundidade: 1")
        self.assertEqual(linhas[1], "Total encontrado: 2")
        self.assertEqual(
            linhas[2],
            "1. AC/DC | Distância: 1 | Gêneros em comum: rock, hard rock",
        )
        self.assertEqual(
            linhas[3], "2. Beatles | Distância: 1 | Gêneros em comum: rock"
        )
        self.assertEqual(len(linhas), 4)

    def test_relacionados_com_profundidade_e_limite(self):
        linhas = self.linhas("--relacionados", "Queen", "--profundidade", "2")
        self.assertEqual(linhas[1], "Total encontrado: 3")
        self.assertEqual(
            linhas[4], "3. Anitta | Distância: 2 | Gêneros: pop, funk"
        )

        linhas = self.linhas(
            "--relacionados", "Queen", "--profundidade", "2", "--limite", "1"
        )
        self.assertEqual(linhas[1], "Total encontrado: 3")
        self.assertEqual(len(linhas), 3)

    def test_relacionados_de_artista_isolado(self):
        linhas = self.linhas("--relacionados", "Cartola")
        self.assertIn("Nenhum artista relacionado.", linhas)

    def test_caminho_mostra_generos_em_cada_salto(self):
        linhas = self.linhas("--caminho", "QUEEN", "anitta")
        self.assertEqual(linhas, [
            "Caminho de Queen até Anitta | Saltos: 2",
            "Queen",
            "  -> Beatles | Gêneros em comum: rock",
            "  -> Anitta | Gêneros em comum: pop",
        ])

    def test_caminho_para_si_mesmo(self):
        linhas = self.linhas("--caminho", "Queen", "Queen")
        self.assertEqual(linhas, ["Caminho de Queen até Queen | Saltos: 0", "Queen"])

    def test_caminho_inalcancavel(self):
        linhas = self.linhas("--caminho", "Queen", "Cartola")
        self.assertEqual(linhas, ["Nenhum caminho entre Queen e Cartola."])

    def test_nome_inexistente_sai_com_erro_limpo(self):
        for argumentos in (
            ("--relacionados", "Inexistente"),
            ("--caminho", "Queen", "Inexistente"),
        ):
            with self.subTest(argumentos=argumentos):
                resultado = self.executar(*argumentos)
                self.assertNotEqual(resultado.returncode, 0)
                self.assertIn("não encontrado", resultado.stderr)
                self.assertNotIn("Traceback", resultado.stderr)

    def test_rejeita_combinacoes_invalidas(self):
        for argumentos in (
            ("--termo", "rock", "--relacionados", "Queen"),
            ("--relacionados", "Queen", "--caminho", "Queen", "Anitta"),
            ("--caminho", "Queen"),
            ("--profundidade", "2"),
            ("--caminho", "Queen", "Anitta", "--profundidade", "2"),
            ("--relacionados", "Queen", "--profundidade", "0"),
            ("--relacionados", "Queen", "--profundidade", "abc"),
            ("--relacionados", "Queen", "--busca", "avl"),
            ("--caminho", "Queen", "Anitta", "--algoritmo", "insertion"),
        ):
            with self.subTest(argumentos=argumentos):
                resultado = self.executar(*argumentos)
                self.assertNotEqual(resultado.returncode, 0)
                self.assertNotIn("Traceback", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
