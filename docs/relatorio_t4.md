# Relatório T4: grafo de artistas por gênero em comum

**Projeto:** Motor de Busca Musical (EDA2 2026-2)
**Etapa:** T4, Grafos
**Dupla:** Felipe Matheus Ribeiro Lopes e Pedro Araujo Lucena

## 1. Objetivo

Do T1 ao T3, o motor responde a uma pergunta: **quais artistas combinam com este termo?** O T4 responde outra: **quais artistas se parecem com este artista, e como ir de um artista a outro?** Para isso, os 553 artistas viram os vértices de um grafo, ligados quando têm gêneros em comum:

- **artistas relacionados**: os vizinhos de um artista, ou os que estão a até N saltos, com BFS;
- **caminho entre dois artistas**: a menor cadeia de artistas que liga um ao outro, com BFS;
- **componentes conexos**: os "nichos" de artistas que não se ligam ao resto, com DFS.

```text
JSON do T1 → gêneros normalizados → índice invertido gênero → artistas → Grafo (lista de adjacência)
           → BFS (relacionados, caminho mínimo) | DFS (percurso, componentes conexos)
```

## 2. Base reaproveitada e o grafo real

- **Dados:** `data/processed/artistas.json` (553 artistas, coletados no T1), sem alterações. Todo artista tem pelo menos um gênero, e nenhum repete gênero depois de normalizado.
- **Gêneros:** normalizados como as chaves do T3 (`strip().lower()`). São 431 gêneros distintos, com popularidade bem desigual: `mpb` (85 artistas), `bossa nova` (56), `sertanejo` (53), `samba` (51), `jazz` (50).
- **Índice invertido:** gênero → lista de ids, é a mesma ideia do índice do T1 e das chaves de gênero que a AVL e a Trie já agrupavam. No T4, cada lista vira um conjunto de arestas.

O grafo real tem estas propriedades (`benchmarks/resumo_t4.md`, seção "Estatísticas do grafo"):

| Medida | Valor |
|---|---:|
| Vértices | 553 |
| Arestas | 15.358 |
| Densidade | 0,10 (10% de todos os pares possíveis) |
| Grau médio / máximo | 55,5 / 197 (Astrud Gilberto) |
| Componentes conexos | 9 |
| Maior componente | 540 artistas (97,6%) |
| Artistas isolados | 6 |
| Diâmetro do maior componente | 5 saltos |
| Distância média no maior componente | 2,32 saltos |

**Pesos:** 85% das arestas têm peso 1 (um gênero em comum): 13.040 de peso 1, 1.982 de peso 2, 269 de peso 3, e 67 com 4 ou mais. As 15 arestas de peso 8 são todos os pares entre 6 artistas de lo-fi (`Chancla`, `Deep in a Dream`, `Gabriel Cavalcanti`, `Lzu.`, `linearwave` e `middt`). Os seis têm exatamente os mesmos 8 gêneros (`lo-fi hip hop`, `boom bap`, `chillwave`...), o que sugere que os gêneros vieram de uma mesma fonte e não de cada artista.

**Os 8 componentes pequenos** são artistas com gêneros que só eles têm: um nicho de 5 artistas de `brega funk`, uma dupla de `horror punk` (`Inquisidores`, `Zumbis do Espaço`) e 6 artistas isolados, como `Fresno` (`post-emo`, `emo-pop`) e `Dudu Nobre` (`samba pagode`). Eles mostram um limite da ligação por gênero exato: `samba pagode` não se liga a `samba`. Mais detalhes na discussão (seção 8).

## 3. Contrato comum

Combinado antes da implementação, para a dupla trabalhar em paralelo, como no T3.

**Modelo:** grafo **não direcionado e ponderado**. Vértice = `id` do artista. Existe aresta entre dois artistas se eles têm pelo menos um gênero em comum. **Peso = número de gêneros em comum.** Não há laços.

| Função / método | Arquivo | Comportamento |
|---|---|---|
| `Grafo.adicionar_vertice(v)` / `adicionar_aresta(u, v, peso)` | `src/graph/grafo.py` | Aresta simétrica; `u == v` é ignorado |
| `Grafo.vizinhos(v)` | | `{vizinho: peso}`, na ordem de inserção; `KeyError` se `v` não existe |
| `Grafo.vertices()`, `num_vertices()`, `num_arestas()`, `grau(v)`, `tem_vertice(v)` | | Cada aresta conta uma vez |
| `construir_grafo(artistas)` | `src/graph/api.py` | Índice invertido; todo artista vira vértice, mesmo isolado, na ordem do JSON |
| `bfs(grafo, origem)` | `src/graph/bfs.py` | `{id: distância em saltos}` de tudo que é alcançável |
| `caminho_mais_curto(grafo, origem, destino)` | | Lista de ids; `[]` se não há caminho; `[origem]` se origem = destino |
| `dfs(grafo, origem)` | `src/graph/dfs.py` | Ids na ordem de visita da DFS |
| `componentes_conexos(grafo)` | | Lista de componentes, do maior para o menor |

Os algoritmos só usam `vizinhos()` e `vertices()`. Por isso a DFS foi escrita e testada com um grafo falso, antes de o `Grafo` existir.

## 4. Estruturas e algoritmos

### Grafo em lista de adjacência (Pedro, `src/graph/grafo.py`)

Um dicionário `id → {vizinho: peso}`. Como os dicionários do Python preservam a ordem de inserção, `vertices()` e `vizinhos()` são determinísticos, e os percursos também. A alternativa, a matriz de adjacência, gastaria 553² ≈ 306 mil células para guardar 15 mil arestas (densidade 0,10). A lista guarda só as arestas que existem, e percorrer os vizinhos de um vértice custa O(grau), não O(V).

### Construção pelo índice invertido (Pedro, `src/graph/api.py`)

Em vez de comparar todos os pares de artistas, a construção percorre os artistas uma vez, preenchendo o índice gênero → ids enquanto avança. Para cada artista novo, ela consulta a lista de cada gênero dele e soma 1 ao peso de cada artista **anterior** encontrado ali. Depois, cria uma aresta para cada artista que somou algum peso, e só então acrescenta o artista novo às listas. Pares sem gênero em comum nunca são examinados. Os gêneros passam por `strip().lower()` e são deduplicados com `dict.fromkeys`, para que um gênero repetido não conte duas vezes.

### BFS (Pedro, `src/graph/bfs.py`)

A BFS usa uma fila `collections.deque` (retirar do início custa O(1); `list.pop(0)` custaria O(n)), um dicionário de distâncias, que também marca os visitados, e um dicionário de pais. `caminho_mais_curto` para assim que tira o destino da fila e reconstrói o caminho seguindo os pais de trás para frente. A BFS visita os vértices em ordem de distância, então a primeira vez que alcança o destino é por um caminho com o menor número de saltos. O peso não entra no caminho mínimo, que conta saltos. O peso é usado para ordenar os relacionados.

### DFS e componentes conexos (Felipe, `src/graph/dfs.py`)

A DFS é **iterativa**, com pilha explícita, pela mesma razão da BST do T3. Num grafo em forma de caminho, a recursão teria uma chamada por vértice e passaria do limite de 1000 do Python. Há um teste com um caminho de 5000 vértices. Para visitar os vizinhos na mesma ordem da DFS recursiva, eles são empilhados **ao contrário**, e o vértice é marcado como visitado quando sai da pilha, não quando entra. Um teste compara a ordem com a de uma DFS recursiva de referência.

`componentes_conexos` percorre os vértices na ordem de inserção e começa uma DFS em cada vértice ainda não visitado. Cada DFS encontra um componente inteiro. No fim, os componentes são ordenados por tamanho, do maior para o menor, com um sort estável: em caso de empate, vale a ordem em que foram encontrados.

### Complexidade

`V` = artistas; `E` = arestas; `g` = gêneros por artista (até 5 nos sintéticos, até 8 nos reais); `k_x` = número de artistas do gênero `x`.

| Operação | Custo | Observação |
|---|---|---|
| Construção ingênua (todos os pares) | O(V² · g) | Examina V(V−1)/2 pares, mesmo sem aresta entre eles |
| Construção por índice invertido | O(V · g + Σ k_x²) | Só examina pares que têm gênero em comum. Se um gênero tem quase todos os artistas, Σ k_x² se aproxima de V² |
| BFS / DFS a partir de uma origem | O(V + E) do componente | Cada vértice entra uma vez, cada aresta é olhada duas vezes |
| Componentes conexos | O(V + E) | Uma DFS por componente, sem revisitar vértices |
| Memória (lista de adjacência) | O(V + E) | A matriz seria O(V²) |

## 5. Integração

Pedro integrou o grafo em `src/servico.py` com duas funções. As duas buscam o artista pelo nome, sem diferenciar maiúsculas, e levantam `ValueError` se ele não existir, o que vira mensagem do `argparse` na CLI:

- `relacionados(artistas, nome, profundidade=1)`: artistas a até N saltos, com BFS, ordenados por distância. Na distância 1, quem tem mais gêneros em comum (o maior peso) vem primeiro; os empates são resolvidos pelo nome.
- `caminho_entre(artistas, nome_a, nome_b)`: os artistas do caminho mínimo.

Na CLI, `--termo`, `--relacionados` e `--caminho` são mutuamente exclusivos, e cada salto mostra os gêneros em comum:

```text
$ python main.py --relacionados "Astrud Gilberto" --limite 3
Relacionados a Astrud Gilberto | Profundidade: 1
Total encontrado: 197
1. Antônio Carlos Jobim | Distância: 1 | Gêneros em comum: bossa nova, brazilian, latin, jazz, mpb, latin jazz
2. Adriana Calcanhotto | Distância: 1 | Gêneros em comum: bossa nova, brazilian, mpb, samba
3. Baden Powell | Distância: 1 | Gêneros em comum: bossa nova, latin, jazz, latin jazz

$ python main.py --caminho "Bungle" "Bicho de Pé"
Caminho de Bungle até Bicho de Pé | Saltos: 5
Bungle
  -> Amon Tobin | Gêneros em comum: drum and bass
  -> Draven Project | Gêneros em comum: electronic
  -> Alcione | Gêneros em comum: samba
  -> Falamansa | Gêneros em comum: pagode
  -> Bicho de Pé | Gêneros em comum: forró universitário
```

Esse é um dos caminhos mais longos do grafo, igual ao diâmetro, e atravessa o catálogo do drum and bass ao forró. Para um artista isolado (`--relacionados "Dudu Nobre"`), a CLI responde "Nenhum artista relacionado".

O serviço reconstrói o grafo a cada chamada: em torno de 8 ms nos dados reais (seção 7), o que é aceitável para uma CLI. Num servidor, o grafo seria construído uma vez e reaproveitado.

`tests/test_grafo_contrato.py` confere, com os 553 artistas reais:

- que `construir_grafo` gera exatamente as mesmas arestas e pesos da construção ingênua por pares;
- que os pesos são simétricos e iguais ao número de gêneros em comum;
- que os componentes cobrem cada vértice uma única vez e que a DFS de qualquer vértice alcança exatamente o próprio componente;
- que as distâncias da BFS são iguais às de uma referência que **não usa fila nem `Grafo`**: ela relaxa `dist[v] = min(dist[u] + 1)` sobre a adjacência calculada direto dos gêneros, até nada mudar;
- que `caminho_mais_curto` começa na origem, termina no destino, só usa arestas existentes e tem exatamente `dist[destino]` saltos.

## 6. Metodologia

Script: `benchmarks/benchmark_grafo.py` (Felipe). Comando da coleta final:

```bash
python -m benchmarks.benchmark_grafo --dados data/processed/artistas.json --repeticoes 10 --tamanhos-sinteticos 1000 2000 --semente 42 --saida benchmarks/resultados_t4.csv
```

**Entradas**

| Origem | Artistas | Para quê |
|---|---|---|
| `real` / `original` | Os 553 artistas do JSON | Uso real do motor |
| `sintetico` / `concentrado` | 1000 e 2000 artistas, 1 a 5 gêneros cada, sorteados de **n/10 gêneros com popularidade Zipf** (o gênero de posição r tem peso 1/r) | Grafo denso, com gêneros "hub" como `mpb` |
| `sintetico` / `disperso` | 1000 e 2000 artistas, 1 a 5 gêneros cada, sorteados **uniformemente de n gêneros** | Grafo esparso |

Os dados reais ficam entre os dois cenários: 431 gêneros para 553 artistas, com alguns gêneros muito populares.

**Medidas**

- `construcao_ms`: construção completa do grafo, ingênua (`pares`) e por índice invertido. A ingênua fica fora acima de 5000 artistas (n²/2 comparações); a exclusão é registrada no resumo.
- `percurso_us`: tempo médio de um percurso completo (BFS e DFS) a partir de 20 origens sorteadas por caso, as mesmas para os dois algoritmos.
- `componentes_ms`: tempo de `componentes_conexos`.
- Estatísticas do grafo, registradas uma vez por caso: vértices, arestas, densidade, grau médio e máximo, número de componentes, tamanho do maior e isolados.

**Validação antes de medir (fora do cronômetro):** as duas construções têm de gerar o mesmo conjunto de arestas e pesos, e BFS e DFS têm de alcançar o mesmo conjunto de vértices de cada origem. Qualquer divergência interrompe a coleta.

**Repetições e reprodução:** 1 aquecimento descartado e 10 repetições, resumidas por mediana e IQR (Q3 − Q1, quartis inclusivos), como no T2 e no T3. As sementes de cada caso são derivadas da semente base 42 por SHA-256. `entradas_t4.json` guarda, por caso, o hash da entrada, os primeiros artistas e as origens sorteadas. Os artistas sintéticos são regenerados pela semente. São 5 casos e **290 medições**, em 69 segundos.

**Ambiente** (de `benchmarks/ambiente_t4.json`): CPython 3.14.6, Linux 6.19.14 (Fedora 43), AMD Ryzen 5 5500U, código na revisão `c24d312e9b45097f6875ce90ef68e394f3aee408` (árvore limpa). Essa revisão já tem o PR #6 do Pedro (grafo, índice invertido, BFS e CLI) mesclado. A memória não foi medida.

## 7. Resultados

Tabelas extraídas de `benchmarks/resumo_t4.md`, que tem os 5 casos com IQR. As 290 medições estão em `benchmarks/resultados_t4.csv`. Os tempos são medianas de 10 repetições.

### Estatísticas dos grafos

| Caso | Arestas | Densidade | Grau médio | Grau máximo | Componentes | Maior componente |
|---|---:|---:|---:|---:|---:|---:|
| real, 553 | 15.358 | 0,101 | 55,5 | 197 | 9 | 540 |
| concentrado, 1000 | 182.789 | 0,366 | 365,6 | 770 | 1 | 1000 |
| disperso, 1000 | 4.187 | 0,008 | 8,4 | 29 | 12 | 988 |
| concentrado, 2000 | 604.954 | 0,303 | 605,0 | 1354 | 1 | 2000 |
| disperso, 2000 | 9.148 | 0,005 | 9,1 | 26 | 23 | 1977 |

### Construção (ms)

| Caso | Todos os pares | Índice invertido | Razão |
|---|---:|---:|---:|
| real, 553 | 27,5 | 7,6 | 3,6× |
| concentrado, 1000 | 139,8 | 87,8 | 1,6× |
| disperso, 1000 | 64,2 | 3,4 | 19× |
| concentrado, 2000 | 987,6 | 525,2 | 1,9× |
| disperso, 2000 | 523,3 | 15,6 | 33× |

### Percurso completo (µs por origem, 20 origens) e componentes (ms)

| Caso | BFS | DFS | DFS ÷ BFS | Componentes conexos (ms) |
|---|---:|---:|---:|---:|
| real, 553 | 1.048 | 1.770 | 1,7× | 1,76 |
| concentrado, 1000 | 10.230 | 18.370 | 1,8× | 18,4 |
| disperso, 1000 | 541 | 765 | 1,4× | 0,87 |
| concentrado, 2000 | 49.820 | 97.370 | 2,0× | 110,0 |
| disperso, 2000 | 2.488 | 3.360 | 1,4× | 3,67 |

## 8. Discussão

**O índice invertido compensa?** Depende de quantos pares de artistas compartilham gênero. A construção ingênua examina sempre V²/2 pares; a do índice só examina os que têm aresta (Σ k_x²). No cenário disperso quase nenhum par tem aresta (densidade de 0,5% a 0,8%), e o índice é 19 a 33 vezes mais rápido. A diferença cresce com n: de 1000 para 2000 artistas, o ingênuo ficou 8 vezes mais lento (64 → 523 ms) e o índice, 4,6 vezes (3,4 → 15,6 ms). No cenário concentrado, com um gênero em quase metade dos artistas, Σ k_x² chega perto de V², e o ganho cai para 1,6–1,9×. Os dados reais ficam no meio (3,6×): gêneros como `mpb` e `bossa nova` formam grupos grandes, mas a maioria dos 431 gêneros tem poucos artistas.

**O custo dos percursos acompanha O(V + E)?** Sim. O que pesa é E, não V: o disperso com 1000 artistas (4.187 arestas) é percorrido mais rápido que o real com 553 (15.358 arestas), e o concentrado com 1000 (183 mil arestas) é cerca de 10 vezes mais lento que o real. Listar todos os componentes custa praticamente o mesmo que uma DFS a partir de uma origem (1,76 contra 1,77 ms nos dados reais), porque o maior componente já tem quase todos os vértices.

**Por que a BFS foi 1,4 a 2 vezes mais rápida que a DFS, se as duas são O(V + E)?** Pelo momento em que cada uma marca o vértice. A BFS marca ao **enfileirar**, então cada vértice entra na fila uma vez só. A DFS marca ao **desempilhar**, que é o que reproduz a ordem da versão recursiva (seção 4). Até lá, um mesmo vértice pode ser empilhado uma vez por vizinho já visitado, e a pilha chega a O(E) entradas. Além disso, a DFS copia a lista de vizinhos para invertê-la. A diferença cresce justamente nos grafos densos (2,0× no concentrado com 2000 artistas), em que cada vértice tem centenas de vizinhos. Uma DFS que marca ao empilhar seria mais rápida, mas visitaria os vértices numa ordem diferente da recursiva. Para os componentes conexos a ordem não importa, então essa é uma otimização possível.

**O que o grafo real diz sobre os dados?** Ele é um "mundo pequeno". 97,6% dos artistas estão num único componente, e nele dois artistas quaisquer estão a no máximo 5 saltos, com média de 2,3. Isso acontece por causa dos artistas "hub", com vários gêneros populares: Astrud Gilberto tem 197 vizinhos, mais de um terço do catálogo. Para recomendação, isso significa que "a 2 saltos" já é quase metade do catálogo. Os relacionados úteis são os vizinhos diretos, ordenados pelo peso, que é o que `--relacionados` faz por padrão.

**Limitação da ligação por gênero exato:** os 13 artistas fora do componente principal não são casos realmente isolados. `Dudu Nobre` (`samba pagode`) não se liga a ninguém de `samba`, e `Fresno` (`post-emo`, `emo-pop`) não se liga a `emo` nem a `pop`. A ligação compara o gênero inteiro, como a busca exata do T1. Ligar também gêneros que **compartilham uma palavra**, ou usar as tags do Last.fm, fica como trabalho futuro.

**Limitações**

- Uma única máquina e um único interpretador (Python puro), como no T3.
- O caso concentrado com 2000 artistas (605 mil arestas) teve IQR perto da metade da mediana na construção e nos percursos. Ali, os números indicam só a ordem de grandeza; os outros casos tiveram IQR abaixo de 20% da mediana.
- Os gêneros sintéticos seguem distribuições escolhidas (Zipf e uniforme), que só aproximam os dados reais.
- O peso conta gêneros em comum, mas não considera a popularidade deles: dividir `mpb` (85 artistas) pesa o mesmo que dividir `horror punk` (2).
- O caminho mínimo conta saltos e ignora o peso. Um caminho "mais forte" (Dijkstra com custo inversamente proporcional ao peso) não foi implementado.
- A memória não foi medida. A comparação entre lista e matriz de adjacência é só de complexidade.

## 9. Divisão e reprodução

| Felipe Matheus Ribeiro Lopes | Pedro Araujo Lucena |
|---|---|
| DFS e componentes conexos (`src/graph/dfs.py`, `tests/test_dfs.py`) | Grafo em lista de adjacência (`src/graph/grafo.py`, `tests/test_grafo.py`) |
| Testes de contrato com dados reais (`tests/test_grafo_contrato.py`) | Construção por índice invertido (`src/graph/api.py`) |
| Benchmark (`benchmarks/benchmark_grafo.py`, `tests/test_benchmark_grafo.py`) | BFS e caminho mínimo (`src/graph/bfs.py`) |
| Coleta (`benchmarks/*_t4.*`), este relatório e o roteiro do vídeo | Integração no serviço e na CLI (`src/servico.py`, `main.py`) |

```bash
python -m unittest discover -s tests -v
python -m benchmarks.benchmark_grafo --repeticoes 2 --tamanhos-sinteticos 1000 --saida /tmp/ensaio_t4.csv   # ensaio rápido
python -m benchmarks.benchmark_grafo --dados data/processed/artistas.json --repeticoes 10 --tamanhos-sinteticos 1000 2000 --semente 42 --saida benchmarks/resultados_t4.csv
```

## 10. Encerramento do semestre

As quatro entregas usaram a mesma base de 553 artistas: busca sequencial e binária (T1), ranking e ordenação (T2), índice em árvores (T3) e, agora, um grafo que responde a perguntas sobre a relação entre os artistas, não só sobre termos. O índice invertido gênero → artistas apareceu nas quatro etapas: como lista ordenada, como chaves da AVL e da Trie e, aqui, como a forma de construir as arestas sem comparar todos os pares.
