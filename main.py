import argparse
import json

from src.search.busca import carregar_dados
from src.graph.api import artista_por_nome, generos_em_comum
from src.servico import BUSCAS, caminho_entre, pesquisar_e_ordenar, relacionados
from src.sort.api import ALGORITMOS


def inteiro_positivo(valor):
    try:
        numero = int(valor)
    except ValueError:
        raise argparse.ArgumentTypeError("Informe um número inteiro.")

    if numero <= 0:
        raise argparse.ArgumentTypeError("O valor deve ser maior que zero.")

    return numero


def main():
    parser = argparse.ArgumentParser(
        description="Motor de busca musical com ranking por relevância."
    )

    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--termo", default="")
    modo.add_argument(
        "--relacionados",
        metavar="NOME",
        help="lista artistas ligados por gênero em comum",
    )
    modo.add_argument(
        "--caminho",
        nargs=2,
        metavar=("NOME_A", "NOME_B"),
        help="menor caminho entre dois artistas no grafo de gêneros",
    )

    # Sem default aqui para saber se foram passados explicitamente.
    parser.add_argument("--busca", choices=list(BUSCAS))
    parser.add_argument("--algoritmo", choices=list(ALGORITMOS))
    parser.add_argument("--profundidade", type=inteiro_positivo)
    parser.add_argument("--limite", type=inteiro_positivo, default=10)
    parser.add_argument(
        "--dados",
        default="data/processed/artistas.json",
    )

    args = parser.parse_args()
    modo_grafo = args.relacionados is not None or args.caminho is not None

    if args.profundidade is not None and args.relacionados is None:
        parser.error("--profundidade só pode ser usada com --relacionados.")
    if modo_grafo and (args.busca or args.algoritmo):
        parser.error("--busca e --algoritmo só valem para a busca por --termo.")

    try:
        artistas = carregar_dados(args.dados)
    except (OSError, json.JSONDecodeError, UnicodeError) as erro:
        parser.error(f"Não foi possível carregar os dados: {erro}")

    try:
        if args.relacionados is not None:
            mostrar_relacionados(
                artistas, args.relacionados, args.profundidade or 1, args.limite
            )
        elif args.caminho is not None:
            mostrar_caminho(artistas, *args.caminho)
        else:
            mostrar_busca(
                artistas,
                args.termo,
                args.busca or "sequencial",
                args.algoritmo or "merge",
                args.limite,
            )
    except ValueError as erro:
        parser.error(str(erro))


def mostrar_busca(artistas, termo, busca, algoritmo, limite):
    resultados = pesquisar_e_ordenar(
        artistas,
        termo,
        busca=busca,
        algoritmo=algoritmo,
    )

    print(f"Busca: {busca} | Ordenação: {algoritmo.title()} Sort")
    print(f"Total encontrado: {len(resultados)}")

    if not resultados:
        print("Nenhum artista encontrado.")
        return

    for posicao, resultado in enumerate(
        resultados[:limite],
        start=1,
    ):
        artista = resultado["artista"]
        generos = ", ".join(artista["generos"]) or "Não informado"

        print(
            f"{posicao}. {artista['nome']} "
            f"| Score: {resultado['score']} "
            f"| Gêneros: {generos}"
        )


def mostrar_relacionados(artistas, nome, profundidade, limite):
    resultados = relacionados(artistas, nome, profundidade)
    origem = artista_por_nome(artistas, nome)

    print(f"Relacionados a {origem['nome']} | Profundidade: {profundidade}")
    print(f"Total encontrado: {len(resultados)}")

    if not resultados:
        print("Nenhum artista relacionado.")
        return

    for posicao, resultado in enumerate(resultados[:limite], start=1):
        artista = resultado["artista"]
        if resultado["distancia"] == 1:
            rotulo = "Gêneros em comum"
            generos = generos_em_comum(origem, artista)
        else:
            rotulo = "Gêneros"
            generos = artista["generos"]

        print(
            f"{posicao}. {artista['nome']} "
            f"| Distância: {resultado['distancia']} "
            f"| {rotulo}: {', '.join(generos) or 'Não informado'}"
        )


def mostrar_caminho(artistas, nome_a, nome_b):
    caminho = caminho_entre(artistas, nome_a, nome_b)

    if not caminho:
        origem = artista_por_nome(artistas, nome_a)
        destino = artista_por_nome(artistas, nome_b)
        print(f"Nenhum caminho entre {origem['nome']} e {destino['nome']}.")
        return

    print(
        f"Caminho de {caminho[0]['nome']} até {caminho[-1]['nome']} "
        f"| Saltos: {len(caminho) - 1}"
    )
    print(caminho[0]["nome"])
    for anterior, atual in zip(caminho, caminho[1:]):
        em_comum = ", ".join(generos_em_comum(anterior, atual))
        print(f"  -> {atual['nome']} | Gêneros em comum: {em_comum}")


if __name__ == "__main__":
    main()
