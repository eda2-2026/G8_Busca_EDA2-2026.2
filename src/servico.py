from src.search.busca import (
    busca_sequencial,
    construir_indice,
    busca_binaria,
    ids_para_artistas,
)
from src.ranking.relevancia import preparar_resultados
from src.sort.api import ALGORITMOS, ordenar
from src.tree.api import INDICES, construir_arvore
from src.graph.api import artista_por_nome, construir_grafo
from src.graph.bfs import bfs, caminho_mais_curto


BUSCAS = ("sequencial", "binaria", "bst", "avl", "trie", "prefixo")


def pesquisar_e_ordenar(artistas, termo, busca="sequencial", algoritmo="merge"):
    if busca not in BUSCAS:
        opcoes = ", ".join(f"'{nome}'" for nome in BUSCAS)
        raise ValueError(f"Busca deve ser uma de: {opcoes}.")

    # INDICES é lido aqui, e não na importação, para a Trie passar a
    # funcionar assim que for registrada em src/tree/api.py.
    if busca == "prefixo" and "trie" not in INDICES:
        raise ValueError("Busca por prefixo requer a Trie.")
    if busca == "trie" and "trie" not in INDICES:
        raise ValueError("Busca 'trie' requer a Trie.")

    if algoritmo not in ALGORITMOS:
        raise ValueError("Algoritmo deve ser 'insertion' ou 'merge'.")

    termo = termo.strip().lower()

    if not termo:
        encontrados = artistas
    elif busca == "sequencial":
        encontrados = busca_sequencial(artistas, termo)
    elif busca == "binaria":
        indice = construir_indice(artistas)
        ids = busca_binaria(indice, termo)
        encontrados = ids_para_artistas(ids, artistas)
    elif busca == "prefixo":
        ids = construir_arvore(artistas, "trie").buscar_prefixo(termo)
        encontrados = ids_para_artistas(ids, artistas)
    else:
        ids = construir_arvore(artistas, busca).buscar(termo)
        encontrados = ids_para_artistas(ids, artistas)

    unicos = []
    ids_vistos = set()

    for artista in encontrados:
        if artista["id"] not in ids_vistos:
            unicos.append(artista)
            ids_vistos.add(artista["id"])

    resultados = preparar_resultados(unicos, termo)

    return ordenar(
        resultados,
        algoritmo,
        key=lambda item: item["chave"],
    )


def _buscar_artista(artistas, nome):
    artista = artista_por_nome(artistas, nome)
    if artista is None:
        raise ValueError(f"Artista '{nome.strip()}' não encontrado.")
    return artista


def relacionados(artistas, nome, profundidade=1):
    """Artistas a até `profundidade` saltos no grafo de gêneros.

    Ordena por distância; na distância 1, pelo peso da aresta direta
    (mais gêneros em comum primeiro); empates, pelo nome.
    """
    if profundidade < 1:
        raise ValueError("Profundidade deve ser maior ou igual a 1.")

    origem = _buscar_artista(artistas, nome)
    grafo = construir_grafo(artistas)
    distancias = bfs(grafo, origem["id"])
    diretos = grafo.vizinhos(origem["id"])

    resultados = []
    for artista in artistas:
        distancia = distancias.get(artista["id"])
        if distancia is None or distancia == 0 or distancia > profundidade:
            continue
        resultados.append({
            "artista": artista,
            "distancia": distancia,
            "peso": diretos[artista["id"]] if distancia == 1 else None,
        })

    resultados.sort(key=lambda r: (
        r["distancia"],
        -(r["peso"] or 0),
        r["artista"]["nome"].lower(),
    ))
    return resultados


def caminho_entre(artistas, nome_a, nome_b):
    origem = _buscar_artista(artistas, nome_a)
    destino = _buscar_artista(artistas, nome_b)
    grafo = construir_grafo(artistas)
    ids = caminho_mais_curto(grafo, origem["id"], destino["id"])
    return ids_para_artistas(ids, artistas)
