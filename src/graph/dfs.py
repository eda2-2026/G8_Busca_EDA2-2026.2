def dfs(grafo, origem):
    """Busca em profundidade iterativa a partir de `origem`.

    Devolve os vértices na ordem de visita, a mesma da DFS recursiva:
    os vizinhos são explorados na ordem de inserção. É iterativa (pilha
    explícita) para não estourar o limite de recursão do Python em
    componentes grandes. Complexidade O(V + E) do componente.
    """
    grafo.vizinhos(origem)  # KeyError se a origem não existe

    visitados = set()
    ordem = []
    pilha = [origem]

    while pilha:
        v = pilha.pop()
        if v in visitados:
            continue
        visitados.add(v)
        ordem.append(v)
        # Empilha ao contrário para o primeiro vizinho sair primeiro.
        for w in reversed(list(grafo.vizinhos(v))):
            if w not in visitados:
                pilha.append(w)

    return ordem


def componentes_conexos(grafo):
    """Lista os componentes conexos, do maior para o menor.

    Cada componente vem na ordem da DFS a partir do seu primeiro vértice
    (ordem de inserção). Em empates de tamanho, vale a ordem em que os
    componentes foram encontrados. Complexidade O(V + E).
    """
    vistos = set()
    componentes = []

    for v in grafo.vertices():
        if v in vistos:
            continue
        componente = dfs(grafo, v)
        vistos.update(componente)
        componentes.append(componente)

    componentes.sort(key=len, reverse=True)  # sort é estável
    return componentes
