class Grafo:
    """Grafo não direcionado e ponderado, em lista de adjacência.

    Cada vértice aponta para um dicionário {vizinho: peso}. Como os
    dicionários do Python preservam a ordem de inserção, vertices() e
    vizinhos() devolvem os itens na ordem em que foram adicionados.
    """

    def __init__(self):
        self._adjacencia = {}
        self._arestas = 0

    def adicionar_vertice(self, v):
        if v not in self._adjacencia:
            self._adjacencia[v] = {}

    def adicionar_aresta(self, u, v, peso):
        self.adicionar_vertice(u)
        self.adicionar_vertice(v)
        if u == v:
            return
        if v not in self._adjacencia[u]:
            self._arestas += 1
        self._adjacencia[u][v] = peso
        self._adjacencia[v][u] = peso

    def vizinhos(self, v):
        return dict(self._adjacencia[v])

    def vertices(self):
        return list(self._adjacencia)

    def tem_vertice(self, v):
        return v in self._adjacencia

    def num_vertices(self):
        return len(self._adjacencia)

    def num_arestas(self):
        return self._arestas

    def grau(self, v):
        return len(self._adjacencia[v])
