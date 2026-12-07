"""Benchmark do T4: grafo de artistas ligados por gênero em comum.

Mede, sobre os mesmos artistas:
  - construcao_ms: montar o grafo comparando todos os pares (ingênuo, O(n² · g))
    ou pelo índice invertido gênero -> artistas (O(n · g + Σ k²), k = artistas por gênero);
  - percurso_us: tempo médio de um percurso completo (BFS × DFS) a partir de origens sorteadas;
  - componentes_ms: tempo de listar os componentes conexos;
  - estatísticas do grafo (vértices, arestas, densidade, graus, componentes), uma vez por caso.

Uso:
    python -m benchmarks.benchmark_grafo --repeticoes 2 --tamanhos-sinteticos 500 --saida /tmp/ensaio_t4.csv
"""

import argparse
import csv
import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

from benchmarks.benchmark_ordenacao import coletar_ambiente, derivar_semente, inteiro_minimo
from src.graph.dfs import componentes_conexos, dfs
from src.graph.grafo import Grafo
from src.search.busca import carregar_dados

# concentrado: poucos gêneros, com popularidade desigual (Zipf) -> grafo denso, gêneros "hub".
# disperso: muitos gêneros, sorteio uniforme -> grafo esparso.
CENARIOS_SINTETICOS = ("concentrado", "disperso")
GENEROS_POR_ARTISTA = (1, 5)
# A construção ingênua compara n²/2 pares; acima disso a coleta levaria minutos por repetição.
LIMITE_PARES = 5000
ORIGENS = 20
CAMPOS_CSV = [
    "caso_id", "origem", "n", "cenario", "estrutura", "medida",
    "detalhe", "repeticao", "semente", "valor",
]
ESTATISTICAS = (
    "vertices", "arestas", "densidade", "grau_medio", "grau_max",
    "componentes", "maior_componente", "isolados",
)


# --- Construções -----------------------------------------------------------------

def generos_normalizados(artista):
    """Gêneros como no T3 (strip + lower), sem repetição e na ordem do JSON."""
    return list(dict.fromkeys(g.strip().lower() for g in artista["generos"]))


def construir_por_pares(artistas):
    """Ingênuo: compara todo par de artistas pela interseção dos gêneros."""
    grafo = Grafo()
    conjuntos = []
    for artista in artistas:
        grafo.adicionar_vertice(artista["id"])
        conjuntos.append((artista["id"], set(generos_normalizados(artista))))

    for i, (u, generos_u) in enumerate(conjuntos):
        for v, generos_v in conjuntos[i + 1:]:
            comum = len(generos_u & generos_v)
            if comum:
                grafo.adicionar_aresta(u, v, comum)
    return grafo


def construir_por_indice_referencia(artistas):
    """Índice invertido gênero -> ids; cada par de um mesmo gênero soma 1 ao peso.

    Referência local, usada só se src.graph.api ainda não tiver construir_grafo.
    """
    grafo = Grafo()
    indice = {}
    for artista in artistas:
        grafo.adicionar_vertice(artista["id"])
        for genero in generos_normalizados(artista):
            indice.setdefault(genero, []).append(artista["id"])

    pesos = {}
    for ids in indice.values():
        for i, u in enumerate(ids):
            for v in ids[i + 1:]:
                par = (u, v)
                pesos[par] = pesos.get(par, 0) + 1
    for (u, v), peso in pesos.items():
        grafo.adicionar_aresta(u, v, peso)
    return grafo


def construcoes_disponiveis():
    try:
        from src.graph.api import construir_grafo
    except ImportError:
        construir_grafo = construir_por_indice_referencia
    return {"pares": construir_por_pares, "indice_invertido": construir_grafo}


def percursos_disponiveis():
    percursos = {}
    try:
        from src.graph.bfs import bfs
    except ImportError:
        bfs = None
    if bfs is not None:
        percursos["bfs"] = bfs
    percursos["dfs"] = dfs
    return percursos


def arestas(grafo):
    """Conjunto canônico {(min, max, peso)} para comparar grafos."""
    saida = set()
    for u in grafo.vertices():
        for v, peso in grafo.vizinhos(u).items():
            a, b = (u, v) if str(u) <= str(v) else (v, u)
            saida.add((a, b, peso))
    return saida


# --- Preparação dos casos (tudo fora do cronômetro) --------------------------------

def gerar_artistas_sinteticos(n, cenario, semente):
    rng = random.Random(semente)
    if cenario == "concentrado":
        total_generos = max(10, n // 10)
        pesos = [1 / posicao for posicao in range(1, total_generos + 1)]
    elif cenario == "disperso":
        total_generos = n
        pesos = None
    else:
        raise ValueError(f"cenário desconhecido: {cenario}")

    generos = [f"g{i}" for i in range(total_generos)]
    minimo, maximo = GENEROS_POR_ARTISTA
    artistas = []
    for i in range(n):
        quantidade = min(rng.randint(minimo, maximo), total_generos)
        escolhidos = []
        while len(escolhidos) < quantidade:
            genero = rng.choices(generos, weights=pesos)[0]
            if genero not in escolhidos:
                escolhidos.append(genero)
        artistas.append({"id": f"s{i}", "nome": f"artista {i}", "generos": escolhidos})
    return artistas


def sortear_origens(artistas, semente, quantidade=ORIGENS):
    ids = [a["id"] for a in artistas]
    rng = random.Random(semente)
    return rng.sample(ids, min(quantidade, len(ids)))


def _novo_caso(origem, cenario, artistas, semente, construcoes):
    n = len(artistas)
    caso_id = f"{origem}-{n}-{cenario}"
    semente_caso = derivar_semente(semente, caso_id)
    nomes = list(construcoes)
    if "pares" in nomes and n > LIMITE_PARES:
        nomes.remove("pares")
    return {
        "caso_id": caso_id,
        "origem": origem,
        "n": n,
        "cenario": cenario,
        "semente": semente_caso,
        "artistas": artistas,
        "origens": sortear_origens(artistas, derivar_semente(semente_caso, "origens")),
        "construcoes": nomes,
    }


def montar_casos(artistas, tamanhos, semente, construcoes):
    casos = []
    if artistas:
        casos.append(_novo_caso("real", "original", artistas, semente, construcoes))
    for n in tamanhos:
        for cenario in CENARIOS_SINTETICOS:
            sinteticos = gerar_artistas_sinteticos(n, cenario, derivar_semente(semente, "sintetico", n, cenario))
            casos.append(_novo_caso("sintetico", cenario, sinteticos, semente, construcoes))
    return casos


def observar_casos(casos, construcoes, percursos):
    observacoes = []
    if construcoes["indice_invertido"] is construir_por_indice_referencia:
        observacoes.append("src.graph.api sem construir_grafo: índice invertido medido com a "
                           "referência local do benchmark")
    if "bfs" not in percursos:
        observacoes.append("src.graph.bfs indisponível: BFS não medida")
    for caso in casos:
        if "pares" not in caso["construcoes"]:
            observacoes.append(f"{caso['caso_id']}: construção ingênua fora do caso "
                               f"(n > {LIMITE_PARES}: n²/2 comparações de pares)")
    return observacoes


# --- Medição -----------------------------------------------------------------------

class ErroValidacao(AssertionError):
    """As construções ou os percursos discordam: a coleta é interrompida."""


def _visitados(resultado):
    return set(resultado) if not isinstance(resultado, dict) else set(resultado.keys())


def validar(caso, construcoes, percursos):
    """Fora do cronômetro: as construções geram o mesmo grafo e os percursos alcançam o mesmo conjunto."""
    grafos = {nome: construcoes[nome](caso["artistas"]) for nome in caso["construcoes"]}
    referencia = None
    for nome, grafo in grafos.items():
        if grafo.num_vertices() != caso["n"]:
            raise ErroValidacao(f"{caso['caso_id']}/{nome}: {grafo.num_vertices()} vértices, esperado {caso['n']}")
        atual = arestas(grafo)
        if referencia is None:
            referencia = atual
        elif atual != referencia:
            raise ErroValidacao(f"{caso['caso_id']}/{nome}: arestas diferentes das outras construções")

    grafo = next(iter(grafos.values()))
    for origem in caso["origens"]:
        alcancados = {nome: _visitados(f(grafo, origem)) for nome, f in percursos.items()}
        if len({frozenset(a) for a in alcancados.values()}) > 1:
            raise ErroValidacao(f"{caso['caso_id']}: percursos de '{origem}' alcançam conjuntos diferentes")
    return grafo


def estatisticas(grafo):
    n = grafo.num_vertices()
    m = grafo.num_arestas()
    graus = [grafo.grau(v) for v in grafo.vertices()]
    componentes = componentes_conexos(grafo)
    return {
        "vertices": n,
        "arestas": m,
        "densidade": (2 * m / (n * (n - 1))) if n > 1 else 0.0,
        "grau_medio": (2 * m / n) if n else 0.0,
        "grau_max": max(graus, default=0),
        "componentes": len(componentes),
        "maior_componente": len(componentes[0]) if componentes else 0,
        "isolados": sum(1 for g in graus if g == 0),
    }


def executar_caso(caso, repeticoes, construcoes=None, percursos=None):
    construcoes = construcoes or construcoes_disponiveis()
    percursos = percursos or percursos_disponiveis()
    grafo_validado = validar(caso, construcoes, percursos)

    base = {k: caso[k] for k in ("caso_id", "origem", "n", "cenario", "semente")}
    linhas = []

    def registrar(estrutura, medida, repeticao, valor, detalhe=""):
        linhas.append({**base, "estrutura": estrutura, "medida": medida, "detalhe": detalhe,
                       "repeticao": repeticao, "valor": valor})

    for medida, valor in estatisticas(grafo_validado).items():
        registrar("grafo", medida, 1, valor)

    # repetição 0 = aquecimento descartado
    for repeticao in range(repeticoes + 1):
        grafo = None
        for nome in caso["construcoes"]:
            inicio = time.perf_counter_ns()
            grafo = construcoes[nome](caso["artistas"])
            fim = time.perf_counter_ns()
            if repeticao:
                registrar(nome, "construcao_ms", repeticao, (fim - inicio) / 1_000_000)

        for nome, percorrer in percursos.items():
            inicio = time.perf_counter_ns()
            for origem in caso["origens"]:
                percorrer(grafo, origem)
            fim = time.perf_counter_ns()
            if repeticao:
                registrar(nome, "percurso_us", repeticao, (fim - inicio) / len(caso["origens"]) / 1000)

        inicio = time.perf_counter_ns()
        componentes_conexos(grafo)
        fim = time.perf_counter_ns()
        if repeticao:
            registrar("dfs", "componentes_ms", repeticao, (fim - inicio) / 1_000_000)

    return linhas


# --- Resumo e arquivos -------------------------------------------------------------

CHAVES_GRUPO = ("caso_id", "origem", "n", "cenario", "estrutura", "medida", "detalhe")


def resumir(linhas):
    grupos = {}
    for linha in linhas:
        chave = tuple(linha[k] for k in CHAVES_GRUPO)
        grupos.setdefault(chave, []).append(float(linha["valor"]))

    resumo = []
    for chave, valores in grupos.items():
        if len(valores) >= 2:
            q1, _, q3 = statistics.quantiles(valores, n=4, method="inclusive")
            iqr = q3 - q1
        else:
            iqr = 0.0
        resumo.append({
            **dict(zip(CHAVES_GRUPO, chave)),
            "mediana": statistics.median(valores),
            "iqr": iqr,
            "repeticoes": len(valores),
        })
    return resumo


def _fmt(valor):
    if float(valor).is_integer() and abs(valor) < 1e9:
        return str(int(valor))
    return f"{valor:.4g}"


def _tabela(resumo, medidas, colunas, com_iqr=True):
    """Uma linha por caso; colunas = estruturas (tempo) ou medidas (estatísticas)."""
    linhas_tabela = {}
    for item in resumo:
        if item["medida"] not in medidas:
            continue
        coluna = item["medida"] if len(medidas) > 1 else item["estrutura"]
        if coluna not in colunas:
            continue
        texto = _fmt(item["mediana"])
        if com_iqr:
            texto += f" ({_fmt(item['iqr'])})"
        linhas_tabela.setdefault((item["origem"], item["n"], item["cenario"]), {})[coluna] = texto
    if not linhas_tabela:
        return ""

    saida = ["| " + " | ".join(["Origem", "n", "Cenário", *colunas]) + " |",
             "|---|---:|---|" + "---:|" * len(colunas)]
    for (origem, n, cenario), valores in linhas_tabela.items():
        celulas = [origem, str(n), cenario] + [valores.get(c, "—") for c in colunas]
        saida.append("| " + " | ".join(celulas) + " |")
    return "\n".join(saida)


def formatar_resumo(resumo, ambiente, nome_csv):
    partes = [
        "# Resumo do benchmark T4 — grafo de artistas por gênero em comum",
        "",
        f"Gerado a partir de `{nome_csv}`. Revisão do código: `{ambiente['git_revisao']}` "
        f"(árvore {ambiente['git_arvore']}). Dataset SHA-256: `{ambiente['dataset_sha256']}`.",
        f"Repetições por caso: {ambiente['configuracao']['repeticoes']} (mais 1 aquecimento "
        "descartado). Valores: mediana e, entre parênteses, IQR (Q3 − Q1, quartis inclusivos). "
        "`n` = número de artistas (vértices). — = não medido no caso.",
        "",
    ]
    for observacao in ambiente["observacoes"]:
        partes += [f"> {observacao}", ""]

    secoes = [
        ("Estatísticas do grafo", _tabela(resumo, ESTATISTICAS, list(ESTATISTICAS), com_iqr=False)),
        ("Construção do grafo (ms)", _tabela(resumo, ("construcao_ms",), ["pares", "indice_invertido"])),
        (f"Percurso completo (µs por origem, {ORIGENS} origens)", _tabela(resumo, ("percurso_us",), ["bfs", "dfs"])),
        ("Componentes conexos (ms)", _tabela(resumo, ("componentes_ms",), ["dfs"])),
    ]
    for titulo, tabela in secoes:
        if tabela:
            partes += [f"## {titulo}", "", tabela, ""]
    return "\n".join(partes)


def caminhos_derivados(saida):
    saida = Path(saida)
    nome = saida.stem
    sufixo = nome[len("resultados_"):] if nome.startswith("resultados_") else nome
    return {
        "ambiente": saida.with_name(f"ambiente_{sufixo}.json"),
        "entradas": saida.with_name(f"entradas_{sufixo}.json"),
        "resumo": saida.with_name(f"resumo_{sufixo}.md"),
    }


def escrever_entradas(caminho, casos):
    # Os artistas sintéticos são regenerados pela semente; aqui ficam o hash da entrada
    # (para conferir a reprodução), os primeiros artistas e as origens sorteadas.
    descricoes = []
    for caso in casos:
        sequencia = "\n".join(
            f"{a['id']}\t{','.join(generos_normalizados(a))}" for a in caso["artistas"]
        ).encode("utf-8")
        descricoes.append(json.dumps({
            "caso_id": caso["caso_id"],
            "origem": caso["origem"],
            "n": caso["n"],
            "cenario": caso["cenario"],
            "semente": caso["semente"],
            "construcoes": caso["construcoes"],
            "entrada_sha256": hashlib.sha256(sequencia).hexdigest(),
            "primeiros_artistas": [
                {"id": a["id"], "generos": generos_normalizados(a)} for a in caso["artistas"][:5]
            ],
            "origens": caso["origens"],
        }, ensure_ascii=False))
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(descricoes) + "\n]\n")


def criar_parser():
    parser = argparse.ArgumentParser(
        description="Compara construções do grafo de artistas e percursos BFS × DFS (T4)."
    )
    parser.add_argument("--dados", default="data/processed/artistas.json",
                        help="JSON de artistas (padrão: %(default)s)")
    parser.add_argument("--repeticoes", type=inteiro_minimo(2), default=10,
                        help="repetições medidas por caso, >= 2 (padrão: %(default)s)")
    parser.add_argument("--tamanhos-sinteticos", type=inteiro_minimo(2), nargs="+",
                        default=[1000, 2000],
                        help="números de artistas dos conjuntos sintéticos (padrão: %(default)s)")
    parser.add_argument("--semente", type=int, default=42,
                        help="semente base dos sorteios (padrão: %(default)s)")
    parser.add_argument("--saida", default="benchmarks/resultados_t4.csv",
                        help="CSV de destino (padrão: %(default)s)")
    return parser


def executar(args, argv):
    construcoes = construcoes_disponiveis()
    percursos = percursos_disponiveis()
    configuracao = {
        "dados": args.dados,
        "repeticoes": args.repeticoes,
        "tamanhos_sinteticos": args.tamanhos_sinteticos,
        "semente": args.semente,
        "saida": args.saida,
        "construcoes": list(construcoes),
        "percursos": list(percursos),
        "origens_por_caso": ORIGENS,
        "generos_por_artista": list(GENEROS_POR_ARTISTA),
        "limite_pares": LIMITE_PARES,
    }
    artistas = carregar_dados(args.dados)
    casos = montar_casos(artistas, args.tamanhos_sinteticos, args.semente, construcoes)
    observacoes = observar_casos(casos, construcoes, percursos)
    ambiente = coletar_ambiente(args.dados, argv, configuracao, observacoes)
    ambiente["comando"] = " ".join(["python -m benchmarks.benchmark_grafo", *argv])
    ambiente.pop("selecao_catalogo", None)

    linhas = []
    for caso in casos:
        linhas.extend(executar_caso(caso, args.repeticoes, construcoes, percursos))

    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    derivados = caminhos_derivados(saida)
    with open(saida, "w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS_CSV)
        escritor.writeheader()
        escritor.writerows(linhas)
    with open(derivados["ambiente"], "w", encoding="utf-8") as f:
        json.dump(ambiente, f, ensure_ascii=False, indent=2)
        f.write("\n")
    escrever_entradas(derivados["entradas"], casos)
    with open(derivados["resumo"], "w", encoding="utf-8") as f:
        f.write(formatar_resumo(resumir(linhas), ambiente, saida.name))
    return linhas, len(casos)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    args = criar_parser().parse_args(argv)
    try:
        linhas, total_casos = executar(args, argv)
    except (OSError, json.JSONDecodeError) as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
    except ErroValidacao as erro:
        print(f"erro de validação, coleta interrompida: {erro}", file=sys.stderr)
        return 1
    print(f"{total_casos} casos, {len(linhas)} medições gravadas em {args.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
