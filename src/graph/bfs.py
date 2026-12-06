from collections import deque


def _percorrer(grafo, origem, destino=None):
    """BFS a partir de origem, guardando distância e pai de cada vértice.

    Cada vértice entra na fila uma vez e cada lista de adjacência é lida
    uma vez: O(V + E). Os pesos são ignorados (conta saltos). Se destino
    for informado, para assim que ele é alcançado.
    """
    grafo.vizinhos(origem)  # KeyError se a origem não existe
    distancias = {origem: 0}
    pais = {origem: None}
    fila = deque([origem])

    while fila:
        atual = fila.popleft()
        if atual == destino:
            break
        for vizinho in grafo.vizinhos(atual):
            if vizinho not in distancias:
                distancias[vizinho] = distancias[atual] + 1
                pais[vizinho] = atual
                fila.append(vizinho)

    return distancias, pais


def bfs(grafo, origem):
    distancias, _ = _percorrer(grafo, origem)
    return distancias


def caminho_mais_curto(grafo, origem, destino):
    if not grafo.tem_vertice(destino):
        raise KeyError(destino)

    _, pais = _percorrer(grafo, origem, destino)
    if destino not in pais:
        return []

    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = pais[atual]
    caminho.reverse()
    return caminho
