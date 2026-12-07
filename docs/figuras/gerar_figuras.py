"""Gera as figuras dos vídeos (SVG -> PNG 1600x900) em docs/figuras/."""
import subprocess
import sys
from pathlib import Path

DEST = Path(sys.argv[1])
DEST.mkdir(parents=True, exist_ok=True)
SVGDIR = Path(__file__).parent / "svg"
SVGDIR.mkdir(exist_ok=True)

W, H = 1600, 900
INK = "#141414"
MUTE = "#5d6066"
LINE = "#c9ccd2"
BLUE = "#2552d0"
BLUE_T = "#e6edff"
ORANGE = "#d9431a"
ORANGE_T = "#ffeee6"
GREEN = "#1d8a4e"
GREEN_T = "#e3f5ea"
GRAY_T = "#f1f2f4"
FONT = "Noto Sans, DejaVu Sans, sans-serif"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def doc(titulo, subtitulo, corpo, rodape=""):
    pe = ""
    if rodape:
        pe = (f'<rect x="0" y="{H-110}" width="{W}" height="110" fill="{GRAY_T}"/>'
              f'<text x="80" y="{H-45}" font-size="30" fill="{INK}">{rodape}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">
<defs>
<marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
<marker id="setaL" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ORANGE}"/></marker>
</defs>
<rect width="{W}" height="{H}" fill="#ffffff"/>
<text x="80" y="88" font-size="50" font-weight="800" fill="{INK}">{titulo}</text>
<text x="80" y="136" font-size="28" fill="{MUTE}">{subtitulo}</text>
{corpo}
{pe}
</svg>'''


def caixa(x, y, w, h, texto, fill="#fff", stroke=LINE, cor=INK, tam=40, peso=700, sub=None, sw=3):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    if sub is None:
        s += f'<text x="{x+w/2}" y="{y+h/2+tam*0.36}" font-size="{tam}" font-weight="{peso}" fill="{cor}" text-anchor="middle">{texto}</text>'
    else:
        s += f'<text x="{x+w/2}" y="{y+h/2-4}" font-size="{tam}" font-weight="{peso}" fill="{cor}" text-anchor="middle">{texto}</text>'
        s += f'<text x="{x+w/2}" y="{y+h/2+34}" font-size="28" fill="{cor}" text-anchor="middle">{sub}</text>'
    return s


def no(x, y, r, texto, fill="#fff", stroke=INK, cor=INK, tam=40, sw=4, duplo=False):
    s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    if duplo:
        s += f'<circle cx="{x}" cy="{y}" r="{r-8}" fill="none" stroke="{stroke}" stroke-width="2"/>'
    s += f'<text x="{x}" y="{y+tam*0.36}" font-size="{tam}" font-weight="700" fill="{cor}" text-anchor="middle">{texto}</text>'
    return s


def aresta(x1, y1, x2, y2, r1=0, r2=0, cor=INK, sw=4, traco="", seta=False):
    import math
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    a, b = (x1 + ux * r1, y1 + uy * r1), (x2 - ux * r2, y2 - uy * r2)
    extra = f' stroke-dasharray="{traco}"' if traco else ""
    m = ' marker-end="url(#seta)"' if seta else ""
    return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{cor}" stroke-width="{sw}"{extra}{m}/>'


def texto(x, y, t, tam=28, cor=INK, peso=400, ancora="start"):
    return f'<text x="{x}" y="{y}" font-size="{tam}" font-weight="{peso}" fill="{cor}" text-anchor="{ancora}">{t}</text>'


def selo(x, y, t, fill, cor="#fff", tam=26):
    w = 22 + len(t) * tam * 0.6
    return (f'<rect x="{x-w/2}" y="{y-24}" width="{w}" height="40" rx="20" fill="{fill}"/>'
            f'<text x="{x}" y="{y+5}" font-size="{tam}" font-weight="700" fill="{cor}" text-anchor="middle">{t}</text>')


FIGS = {}

# ---------------------------------------------------------------- T2 insertion
def t2_insertion():
    bw, bh, gap, x0 = 180, 110, 30, 330
    xs = [x0 + i * (bw + gap) for i in range(3)]
    linhas = [
        ("Início", ["−40", "−100", "−70"], 1, 1, None, "Parte ordenada: só o −40"),
        ("Pega o −100", ["−100", "−40", "−70"], 2, 2, (0, 1), "−40 é maior que −100: desloca"),
        ("Pega o −70", ["−100", "−70", "−40"], 3, None, (1, 2), "−40 é maior: desloca|−100 não é maior: para"),
    ]
    corpo = ""
    for i, (rot, vals, ordenados, atual, desloc, nota) in enumerate(linhas):
        y = 230 + i * 205
        corpo += texto(80, y + bh / 2 + 12, rot, 34, INK, 700)
        for j, v in enumerate(vals):
            if j < ordenados:
                corpo += caixa(xs[j], y, bw, bh, v, BLUE_T, BLUE, BLUE)
            elif j == atual:
                corpo += caixa(xs[j], y, bw, bh, v, ORANGE_T, ORANGE, ORANGE)
            else:
                corpo += caixa(xs[j], y, bw, bh, v, "#fff", LINE, MUTE)
        if ordenados < 3:
            bx = xs[ordenados] - gap / 2
            corpo += f'<line x1="{bx}" y1="{y-14}" x2="{bx}" y2="{y+bh+14}" stroke="{INK}" stroke-width="6"/>'
        if desloc:
            a, b = desloc
            xa, xb = xs[a] + bw / 2, xs[b] + bw / 2
            corpo += (f'<path d="M{xa},{y-8} C{xa},{y-50} {xb},{y-50} {xb},{y-12}" fill="none" '
                      f'stroke="{ORANGE}" stroke-width="4" marker-end="url(#setaL)"/>')
        partes = nota.split("|")
        for k, parte in enumerate(partes):
            corpo += texto(1010, y + bh / 2 + 10 + (k - (len(partes) - 1) / 2) * 40, parte, 28, MUTE)
    corpo += (selo(1200, 95, "ordenado", BLUE) + selo(1380, 95, "item da vez", ORANGE))
    return doc("Insertion Sort", "Cada item novo entra na parte já ordenada, à esquerda da barra",
               corpo, "Só desloca quem é <tspan font-weight='700'>estritamente maior</tspan>: empatados nunca trocam de lugar (estável).")


FIGS["t2_insertion"] = t2_insertion


def t2_ranking():
    linhas = [("a", "Rock", "rock", "60 + 40", "100"), ("b", "Rock Trio", "rock", "30 + 40", "70"),
              ("c", "Rock", "jazz", "60", "60"), ("d", "Queen", "rock", "40", "40"),
              ("e", "Rock Ensemble", "jazz", "30", "30"), ("f", "Samba Trio", "samba", "0", "0")]
    cols = [(80, "ID", "start"), (200, "Nome", "start"), (560, "Gêneros", "start"), (860, "Conta", "start"), (1180, "Score", "end")]
    corpo = ""
    y0 = 300
    for x, t, a in cols:
        corpo += texto(x, y0 - 30, t, 28, MUTE, 700, a)
    corpo += f'<line x1="80" y1="{y0-12}" x2="1190" y2="{y0-12}" stroke="{INK}" stroke-width="3"/>'
    for i, (id_, nome, gen, conta, sc) in enumerate(linhas):
        y = y0 + 30 + i * 70
        if i % 2 == 0:
            corpo += f'<rect x="70" y="{y-42}" width="1130" height="70" fill="{GRAY_T}"/>'
        for (x, _, a), v in zip(cols, (id_, nome, gen, conta, sc)):
            corpo += texto(x, y + 6, v, 32, BLUE if a == "end" else INK, 700 if a == "end" else 400, a)
    regras = [("nome igual ao termo", "60"), ("nome contém o termo", "30"), ("gênero igual ao termo", "+40")]
    corpo += texto(1260, 240, "Regras", 30, INK, 700)
    for i, (r, v) in enumerate(regras):
        corpo += texto(1260, 300 + i * 95, v, 36, ORANGE, 800) + texto(1260, 336 + i * 95, r, 22, MUTE)
    corpo += texto(1260, 590, "chave = −score", 28, INK, 700)
    corpo += texto(1260, 625, "(crescente: maior", 22, MUTE) + texto(1260, 652, "score sai primeiro)", 22, MUTE)
    return doc("Ranking por relevância", "Exemplo fictício, consulta “rock”",
               corpo, "Só 6 scores possíveis: <tspan font-weight='700'>empate é a regra</tspan>, por isso a ordenação precisa ser estável.")


FIGS["t2_ranking"] = t2_ranking

# ---------------------------------------------------------------- T2 merge
def t2_merge():
    bw, bh, gap, meio = 150, 120, 20, 70
    x0 = (W - (6 * bw + 4 * gap + meio)) / 2

    def xpos(i):
        return x0 + i * (bw + gap) + (meio - gap if i >= 3 else 0)

    origem = {"a": "E", "b": "E", "c": "E", "d": "D", "e": "D", "f": "D"}
    val = {"a": "−40", "b": "−40", "c": "−100", "d": "−40", "e": "−100", "f": "−40"}

    def bloco(letra, x, y):
        if origem[letra] == "E":
            return caixa(x, y, bw, bh, letra, BLUE_T, BLUE, BLUE, 44, sub=val[letra])
        return caixa(x, y, bw, bh, letra, ORANGE_T, ORANGE, ORANGE, 44, sub=val[letra])

    corpo = ""
    filas = [("Entrada", list("abcdef"), 200), ("Ordena cada metade", list("cabedf"), 420), ("Intercala", list("ceabdf"), 660)]
    for rot, letras, y in filas:
        corpo += texto(x0, y - 18, rot, 30, INK, 700)
        if rot != "Intercala":
            for i, l in enumerate(letras):
                corpo += bloco(l, xpos(i), y)
            bx = x0 + 3 * (bw + gap) + (meio - gap) / 2 - gap / 2
            corpo += f'<line x1="{bx}" y1="{y-6}" x2="{bx}" y2="{y+bh+6}" stroke="{INK}" stroke-width="5" stroke-dasharray="10 8"/>'
        else:
            xf = [x0 + i * (6 * bw + 4 * gap + meio - bw) / 5 for i in range(6)]
            pos2 = {l: xpos(i) for i, l in enumerate("cabedf")}
            for i, l in enumerate(letras):
                corpo += (f'<line x1="{pos2[l]+bw/2}" y1="{420+bh+6}" x2="{xf[i]+bw/2}" y2="{y-50}" '
                          f'stroke="{LINE}" stroke-width="3"/>')
            for i, l in enumerate(letras):
                corpo += bloco(l, xf[i], y)
    corpo += selo(1150, 95, "metade esquerda", BLUE) + selo(1390, 95, "metade direita", ORANGE)
    return doc("Merge Sort", "Divide ao meio, ordena cada metade e intercala com dois índices",
               corpo, "a, b, d e f valem −40 e saem na ordem em que entraram: no empate, tira <tspan font-weight='700'>primeiro da esquerda</tspan>.")


FIGS["t2_merge"] = t2_merge

# ---------------------------------------------------------------- T3 BST
def t3_bst():
    r = 58
    corpo = texto(110, 215, "Inserindo a, b, c nessa ordem", 30, INK, 700)
    pts = [(220, 320), (400, 480), (580, 640)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        corpo += aresta(x1, y1, x2, y2, r, r)
    for (x, y), l in zip(pts, "abc"):
        corpo += no(x, y, r, l, ORANGE_T, ORANGE, ORANGE, 46)
    corpo += f'<path d="M720,{320-r} L740,{320-r} L740,{640+r} L720,{640+r}" fill="none" stroke="{MUTE}" stroke-width="3"/>'
    corpo += texto(760, 490, "altura 3", 32, ORANGE, 700)
    corpo += f'<line x1="960" y1="200" x2="960" y2="760" stroke="{LINE}" stroke-width="3"/>'
    corpo += texto(1030, 215, "Mesmas chaves, ordem b, a, c", 30, INK, 700)
    bal = [(1260, 360), (1100, 560), (1420, 560)]
    corpo += aresta(*bal[0], *bal[1], r, r) + aresta(*bal[0], *bal[2], r, r)
    for (x, y), l in zip(bal, "bac"):
        corpo += no(x, y, r, l, BLUE_T, BLUE, BLUE, 46)
    corpo += texto(1260, 700, "altura 2", 32, BLUE, 700, "middle")
    return doc("BST: chaves em ordem viram uma lista",
               "Menor vai para a esquerda, maior para a direita",
               corpo, "No nosso JSON, já ordenado por nome: 979 chaves em ordem → <tspan font-weight='700'>altura 979</tspan> na BST.")


FIGS["t3_bst"] = t3_bst

# ---------------------------------------------------------------- T3 AVL
def t3_avl():
    r = 58
    corpo = texto(110, 215, "Antes: desbalanceada à direita", 30, INK, 700)
    pts = [(220, 350), (400, 510), (580, 670)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        corpo += aresta(x1, y1, x2, y2, r, r)
    cores = [(ORANGE_T, ORANGE), ("#fff", INK), ("#fff", INK)]
    for (x, y), l, (f, s) in zip(pts, "abc", cores):
        corpo += no(x, y, r, l, f, s, s, 46)
    corpo += selo(220, 265, "−2", ORANGE) + selo(400, 425, "−1", MUTE) + selo(580, 585, "0", MUTE)
    corpo += (f'<path d="M760,470 L960,470" stroke="{INK}" stroke-width="6" marker-end="url(#seta)"/>')
    corpo += texto(860, 440, "rotação à esquerda", 28, INK, 700, "middle")
    corpo += texto(860, 520, "(caso RR)", 26, MUTE, 400, "middle")
    corpo += texto(1060, 215, "Depois: b sobe, a desce", 30, INK, 700)
    bal = [(1280, 360), (1120, 560), (1440, 560)]
    corpo += aresta(*bal[0], *bal[1], r, r) + aresta(*bal[0], *bal[2], r, r)
    for (x, y), l in zip(bal, "bac"):
        corpo += no(x, y, r, l, BLUE_T, BLUE, BLUE, 46)
    corpo += selo(1280, 270, "0", BLUE) + selo(1120, 670, "0", BLUE) + selo(1440, 670, "0", BLUE)
    corpo += texto(1110, 760, "fator = altura esq. − altura dir.", 26, MUTE)
    return doc("AVL: rotação corrige o desbalanceamento",
               "Se o fator de um nó sai de −1 a 1, uma rotação reorganiza a árvore",
               corpo, "4 casos: LL e RR com uma rotação, LR e RL com duas. As 979 chaves em ordem → <tspan font-weight='700'>altura 10</tspan>.")


FIGS["t3_avl"] = t3_avl

# ---------------------------------------------------------------- T3 Trie
def t3_trie():
    r = 40
    ytop, ybot, yr = 330, 590, 460
    raiz = (110, yr)
    rr = (250, yr)
    topo = list("ap") + ["␣"] + list("metal")
    xs = [400 + i * 145 for i in range(len(topo))]
    baixo = list("ock")
    corpo = ""
    corpo += aresta(*raiz, *rr, r, r, ORANGE, 5)
    corpo += aresta(*rr, xs[0], ytop, r, r)
    corpo += aresta(*rr, xs[0], ybot, r, r, ORANGE, 5)
    for i in range(len(topo) - 1):
        corpo += aresta(xs[i], ytop, xs[i + 1], ytop, r, r)
    for i in range(len(baixo) - 1):
        corpo += aresta(xs[i], ybot, xs[i + 1], ybot, r, r, ORANGE, 5)
    corpo += (f'<rect x="{xs[0]-r-24}" y="{ybot-r-24}" width="{xs[2]-xs[0]+2*r+48}" height="{2*r+48}" rx="28" '
              f'fill="none" stroke="{ORANGE}" stroke-width="3" stroke-dasharray="10 8"/>')
    corpo += no(*raiz, r, "", "#fff", INK, INK, 34)
    corpo += texto(raiz[0], raiz[1] + 80, "raiz", 24, MUTE, 400, "middle")
    corpo += no(*rr, r, "r", ORANGE_T, ORANGE, ORANGE, 36)
    fim_topo = {1: "rap", 7: "rap metal"}
    for i, c in enumerate(topo):
        fim = i in fim_topo
        corpo += no(xs[i], ytop, r, c, BLUE_T if fim else "#fff", BLUE if fim else INK, BLUE if fim else INK, 36, duplo=fim)
        if fim:
            corpo += texto(xs[i], ytop - 62, fim_topo[i], 26, BLUE, 700, "middle")
    for i, c in enumerate(baixo):
        fim = i == 2
        corpo += no(xs[i], ybot, r, c, ORANGE_T, ORANGE, ORANGE, 36, duplo=fim)
    corpo += texto(xs[2], ybot + 104, "rock", 26, ORANGE, 700, "middle")
    corpo += texto(xs[3] + 20, ybot + 10, "prefixo “ro”: desce 2 letras e recolhe tudo abaixo", 28, ORANGE, 700)
    corpo += texto(xs[3] + 20, ybot + 50, "anel duplo = fim de chave (guarda os ids dos artistas)", 24, MUTE)
    return doc("Trie: um nível por caractere",
               "rap, rap metal e rock compartilham o caminho do r",
               corpo, "Busca em O(m), m = tamanho do termo · custo: <tspan font-weight='700'>7768 nós</tspan> para 979 chaves (AVL: 979).")


FIGS["t3_trie"] = t3_trie

# ---------------------------------------------------------------- T4 grafo ABC
def t4_grafo():
    r = 80
    A, B, C = (330, 560), (800, 330), (1270, 560)
    corpo = ""
    corpo += aresta(*A, *C, r, r, LINE, 4, "14 12")
    corpo += texto(800, 600, "sem gênero em comum: sem aresta", 26, MUTE, 400, "middle")
    corpo += aresta(*A, *B, r, r, BLUE, 6) + aresta(*B, *C, r, r, BLUE, 6)
    corpo += selo(540, 420, "pop · peso 1", BLUE) + selo(1060, 420, "jazz · peso 1", BLUE)
    for (x, y), l, g in ((A, "A", "rock, pop"), (B, "B", "pop, jazz"), (C, "C", "jazz")):
        corpo += no(x, y, r, l, BLUE_T, BLUE, BLUE, 56)
        corpo += texto(x, y + r + 42, g, 28, INK, 400, "middle")
    corpo += texto(80, 245, "Índice invertido", 28, INK, 700)
    corpo += texto(80, 285, "rock → A", 26, MUTE) + texto(80, 320, "pop → A, B", 26, MUTE) + texto(80, 355, "jazz → B, C", 26, MUTE)
    return doc("Grafo de artistas por gênero em comum",
               "Vértice = artista · aresta = gênero em comum · peso = nº de gêneros em comum",
               corpo, "Só liga quem está na mesma lista do índice: pares sem gênero em comum <tspan font-weight='700'>nem são comparados</tspan>.")


FIGS["t4_grafo"] = t4_grafo

# ---------------------------------------------------------------- T4 caminho
def t4_caminho():
    nomes = ["Bungle", "Amon Tobin", "Draven Project", "Alcione", "Falamansa", "Bicho de Pé"]
    generos = ["drum and bass", "electronic", "samba", "pagode", "forró univ."]
    bw, bh, y = 200, 96, 400
    gap = (W - 2 * 60 - 6 * bw) / 5
    xs = [60 + i * (bw + gap) for i in range(6)]
    corpo = ""
    for i in range(5):
        x1, x2 = xs[i] + bw, xs[i + 1]
        corpo += f'<line x1="{x1+4}" y1="{y+bh/2}" x2="{x2-6}" y2="{y+bh/2}" stroke="{INK}" stroke-width="4" marker-end="url(#seta)"/>'
        yl = y - 50 if i % 2 == 0 else y + bh + 70
        corpo += texto((xs[i] + bw + xs[i + 1]) / 2, yl, generos[i], 26, BLUE, 700, "middle")
    for i, n in enumerate(nomes):
        ponta = i in (0, 5)
        corpo += caixa(xs[i], y, bw, bh, n, ORANGE_T if ponta else BLUE_T, ORANGE if ponta else BLUE,
                       ORANGE if ponta else BLUE, 25)
        corpo += texto(xs[i] + bw / 2, y + bh + 160, f"distância {i}", 24, MUTE, 400, "middle")
    return doc("BFS: caminho com menos saltos",
               "python main.py --caminho \"Bungle\" \"Bicho de Pé\"",
               corpo, "A BFS anda em camadas: a 1ª vez que chega ao destino é pelo <tspan font-weight='700'>menor número de saltos</tspan> (5).")


FIGS["t4_caminho"] = t4_caminho

# ---------------------------------------------------------------- T4 DFS e componentes
def t4_componentes():
    r = 50
    P = {"A": (190, 330), "B": (420, 250), "C": (420, 470), "D": (650, 330), "E": (650, 560)}
    arestas1 = [("A", "B"), ("A", "C"), ("B", "D"), ("B", "C"), ("C", "E")]
    ordem = {"A": 1, "B": 2, "D": 3, "C": 4, "E": 5}
    corpo = (f'<rect x="80" y="180" width="700" height="480" rx="24" fill="{BLUE_T}"/>'
             + texto(110, 225, "componente 1", 26, BLUE, 700))
    for u, v in arestas1:
        corpo += aresta(*P[u], *P[v], r, r, BLUE, 4)
    for k, (x, y) in P.items():
        corpo += no(x, y, r, k, "#fff", BLUE, BLUE, 38)
        corpo += selo(x + r - 4, y - r + 4, str(ordem[k]), ORANGE, tam=24)
    corpo += texto(110, 640, "DFS a partir de A: A, B, D, C, E", 28, INK, 700)
    X, Y, Z = (900, 300), (1120, 300), (1010, 540)
    corpo += (f'<rect x="830" y="180" width="360" height="200" rx="24" fill="{ORANGE_T}"/>'
              + texto(850, 225, "componente 2", 26, ORANGE, 700))
    corpo += aresta(*X, *Y, r, r, ORANGE, 4) + no(*X, r, "X", "#fff", ORANGE, ORANGE, 38) + no(*Y, r, "Y", "#fff", ORANGE, ORANGE, 38)
    corpo += (f'<rect x="830" y="420" width="360" height="240" rx="24" fill="{GRAY_T}"/>'
              + texto(850, 465, "isolado", 26, MUTE, 700) + no(*Z, r, "Z", "#fff", MUTE, MUTE, 38))
    corpo += texto(1240, 225, "No grafo real", 30, INK, 700)
    for i, t in enumerate(["9 componentes", "540 artistas no maior", "brega funk: 5", "horror punk: 2",
                           "6 isolados, como", "Dudu Nobre", "(samba pagode)"]):
        corpo += texto(1240, 280 + i * 46, t, 27, INK if i < 4 else MUTE, 400)
    return doc("DFS e componentes conexos",
               "Uma DFS em cada vértice ainda não visitado descobre um componente inteiro",
               corpo, "DFS iterativa, com pilha: vizinhos empilhados <tspan font-weight='700'>ao contrário</tspan>, na mesma ordem da recursiva.")


FIGS["t4_componentes"] = t4_componentes

for nome, f in FIGS.items():
    svg = SVGDIR / f"{nome}.svg"
    svg.write_text(f(), encoding="utf-8")
    subprocess.run(["magick", "-background", "white", f"rsvg:{svg}", str(DEST / f"{nome}.png")], check=True)
    print(nome)
