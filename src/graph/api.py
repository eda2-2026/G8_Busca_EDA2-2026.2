from src.graph.grafo import Grafo


def _generos_normalizados(artista):
    # dict.fromkeys remove repetições mantendo a ordem original.
    return dict.fromkeys(g.strip().lower() for g in artista["generos"])


def construir_grafo(artistas):
    """Constrói o grafo de artistas ligados por gênero em comum.

    Usa um índice invertido gênero -> ids, preenchido conforme os artistas
    são processados: cada artista só é comparado com os anteriores que
    compartilham algum gênero com ele, então pares sem gênero em comum nunca
    são examinados. O peso da aresta é o número de gêneros em comum.
    """
    grafo = Grafo()
    indice = {}

    for artista in artistas:
        id_atual = artista["id"]
        grafo.adicionar_vertice(id_atual)

        em_comum = {}
        for genero in _generos_normalizados(artista):
            ids_do_genero = indice.setdefault(genero, [])
            for outro in ids_do_genero:
                em_comum[outro] = em_comum.get(outro, 0) + 1
            ids_do_genero.append(id_atual)

        for outro, peso in em_comum.items():
            grafo.adicionar_aresta(id_atual, outro, peso)

    return grafo


def generos_em_comum(artista_a, artista_b):
    """Gêneros normalizados em comum, na ordem em que aparecem em artista_a."""
    generos_b = _generos_normalizados(artista_b)
    return [g for g in _generos_normalizados(artista_a) if g in generos_b]


def artista_por_nome(artistas, nome):
    alvo = nome.strip().lower()
    for artista in artistas:
        if artista["nome"].strip().lower() == alvo:
            return artista
    return None
