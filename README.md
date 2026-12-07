# Motor de Busca Musical — EDA2 2026-2

Projeto integrado da disciplina Estrutura de Dados 2 (EDA2), desenvolvido ao longo do semestre em 4 entregas, cada uma introduzindo uma nova estrutura de dados sobre a mesma base de dados musical.

## O que o projeto faz

Um sistema de busca e indexação de artistas/bandas, com dados coletados via APIs musicais (MusicBrainz e Last.fm). A cada entrega, o sistema evolui:

| Entrega | Tema | Data | O que adiciona |
|---|---|---|---|
| T1 | Busca | 31/08 | Busca sequencial vs. busca binária sobre índice ordenado |
| T2 | Ordenação | 12/10 | Ranqueamento de resultados por relevância, com Insertion Sort e Merge Sort |
| T3 | Árvores | 16/11 | Índice reestruturado como árvore (BST/AVL/Trie) |
| T4 | Grafos | 07/12 | Grafo de artistas conectados por gênero em comum |

## Links dos vídeos de entrega

T1 (Busca): https://youtu.be/cE65mJbQSSs

T2 (Ordenação): https://drive.google.com/drive/u/0/folders/1k91oLPzKV4xaQVdamxQyrzdrCeeUo4k3

T3 (Árvores): https://drive.google.com/drive/u/0/folders/1k91oLPzKV4xaQVdamxQyrzdrCeeUo4k3

T4 (Grafos): https://drive.google.com/drive/u/0/folders/1k91oLPzKV4xaQVdamxQyrzdrCeeUo4k3

## Fonte de dados

- **MusicBrainz API** — dados principais: nome, país, ano de formação, gêneros
- **Last.fm API** (opcional) — enriquecimento: tags da comunidade, número de ouvintes

## Estrutura do repositório

```
├── data/
│   ├── raw/          # dados brutos coletados das APIs
│   └── processed/    # dados limpos, prontos pra uso
├── src/
│   ├── collect/      # coleta de dados (MusicBrainz, Last.fm, cache)
│   ├── search/        # algoritmos de busca (T1)
│   ├── ranking/       # cálculo de relevância (T2)
│   ├── sort/          # Insertion Sort, Merge Sort e adaptador (T2)
│   ├── servico.py     # busca + ranking + ordenação (T2)
│   ├── tree/          # BST, AVL, Trie e registro dos índices (T3)
│   └── graph/         # grafo de artistas por gênero em comum, BFS e DFS (T4)
├── benchmarks/        # scripts e resultados de comparação de desempenho (T1 a T4)
├── tests/             # testes unitários (unittest)
├── main.py            # CLI do motor de busca
└── docs/              # relatórios e decisões de cada entrega
```

## Como rodar

```bash
pip install -r requirements.txt
python src/collect/musicbrainz.py   # testa a coleta de dados
```

### Busca com ranking (CLI)

```bash
python main.py --termo rock --busca sequencial --algoritmo merge --limite 10
python main.py --termo rock --busca binaria --algoritmo insertion
python main.py --termo "" --limite 5     # sem termo: lista todo o catálogo
python main.py --termo rock --busca avl
python main.py --termo rock --busca bst --algoritmo insertion
python main.py --termo ro --busca prefixo      # busca por prefixo (Trie)
```

| Opção | Valores | Padrão |
|---|---|---|
| `--termo` | texto da consulta | vazio |
| `--busca` | `sequencial`, `binaria`, `bst`, `avl`, `trie` ou `prefixo` | `sequencial` |
| `--algoritmo` | `insertion` ou `merge` | `merge` |
| `--limite` | inteiro positivo (só limita a exibição, depois de ordenar) | `10` |
| `--dados` | caminho do JSON | `data/processed/artistas.json` |

### Grafo de artistas (CLI do T4)

Dois artistas são vizinhos quando têm pelo menos um gênero em comum; o peso da aresta é o número de gêneros em comum. Os nomes não diferenciam maiúsculas.

```bash
python main.py --relacionados "3030"                      # vizinhos diretos
python main.py --relacionados "3030" --profundidade 2 --limite 20
python main.py --caminho "3030" "5LOVER"                  # menor caminho (BFS)
```

```
$ python main.py --caminho "3030" "5LOVER"
Caminho de 3030 até 5LOVER | Saltos: 2
3030
  -> L7NNON | Gêneros em comum: rap
  -> 5LOVER | Gêneros em comum: trap
```

| Opção | Valores | Padrão |
|---|---|---|
| `--relacionados` | nome do artista; lista quem está a até N saltos, por distância, depois mais gêneros em comum, depois nome | — |
| `--profundidade` | inteiro positivo (só com `--relacionados`) | `1` |
| `--caminho` | dois nomes; mostra o menor caminho em saltos e os gêneros em comum em cada salto | — |

`--termo`, `--relacionados` e `--caminho` são mutuamente exclusivos; `--busca` e `--algoritmo` valem só para `--termo`, e `--limite` vale também para `--relacionados`.

### Testes e benchmark do T2

```bash
python -m unittest discover -s tests -v

# ensaio rápido (grava fora do repositório)
python -m benchmarks.benchmark_ordenacao --repeticoes 2 --tamanhos-sinteticos 100 --saida /tmp/ensaio_t2.csv

# coleta final (regera benchmarks/*_t2.*)
python -m benchmarks.benchmark_ordenacao --dados data/processed/artistas.json --termo rock --repeticoes 10 --tamanhos-sinteticos 100 500 2000 --semente 42 --saida benchmarks/resultados_t2.csv
```

### Benchmark do T3

```bash
# ensaio rápido (grava fora do repositório)
python -m benchmarks.benchmark_arvores --repeticoes 2 --tamanhos-sinteticos 1000 --saida /tmp/ensaio_t3.csv

# coleta final (regera benchmarks/*_t3.*)
python -m benchmarks.benchmark_arvores --dados data/processed/artistas.json --repeticoes 10 --tamanhos-sinteticos 1000 5000 20000 --consultas 200 --semente 42 --saida benchmarks/resultados_t3.csv
```

### Benchmark do T4

```bash
# ensaio rápido (grava fora do repositório)
python -m benchmarks.benchmark_grafo --repeticoes 2 --tamanhos-sinteticos 1000 --saida /tmp/ensaio_t4.csv

# coleta final (regera benchmarks/*_t4.*)
python -m benchmarks.benchmark_grafo --dados data/processed/artistas.json --repeticoes 10 --tamanhos-sinteticos 1000 2000 --semente 42 --saida benchmarks/resultados_t4.csv
```

## 👥 Divisão de Tarefas (T1)

O trabalho foi dividido em duas frentes atuando de forma paralela através do uso de um *mock* temporário, até a integração final dos dados reais:

*   **Felipe Matheus Ribeiro Lopes:** Responsável pela integração com a API do MusicBrainz, script de extração estruturada, montagem do cache local em JSON e limpeza dos dados brutos.
*   **Pedro Araujo Lucena:** Responsável pela lógica de pesquisa, implementando a Busca Sequencial, a construção do Índice Ordenado, a Busca Binária e os scripts parametrizados de Benchmark.

## 📊 Resultados do Benchmark (T1)

Comparamos o tempo de execução da Busca Sequencial ($O(n)$) e da Busca Binária ($O(\log n)$) utilizando o dataset real final coletado da API, que totalizou **553 artistas**. Os testes foram realizados calculando a média de 100 repetições para cada termo.

| Termo Buscado | Busca Sequencial (ms) | Busca Binária (ms) |
|---------------|-----------------------|--------------------|
| `rock`        | 0.8572 ms             | 0.0045 ms          |
| `pop`         | 0.8599 ms             | 0.0042 ms          |
| `termo_inexistente` | 0.6867 ms       | 0.0033 ms          |

**Conclusão:** 
Como esperado pela teoria de complexidade, a Busca Binária se mostrou exponencialmente mais rápida (cerca de 190 a 200 vezes mais rápida) para todos os cenários. Isso confirma a eficiência e a necessidade de se construir um índice ordenado inicial quando o sistema precisará lidar com um volume alto de consultas frequentes.

## 👥 Divisão de Tarefas (T2)

*   **Pedro Araujo Lucena:** ranking por relevância (`src/ranking/`), Insertion Sort estável (`src/sort/insertion.py`), serviço que integra busca, ranking e ordenação (`src/servico.py`, `src/sort/api.py`) e a CLI (`main.py`).
*   **Felipe Matheus Ribeiro Lopes:** Merge Sort estável (`src/sort/merge.py`), testes cruzados dos dois algoritmos, benchmark reproduzível (`benchmarks/benchmark_ordenacao.py`), coleta dos resultados, relatório e roteiro do vídeo.

## 🏆 Ranking de relevância (T2)

Cada artista encontrado recebe uma pontuação: **60** se o nome é igual ao termo, **30** se o nome contém o termo e **+40** se algum gênero contém o termo. A lista é ordenada por pontuação decrescente (a chave de ordenação é `-score`), e os dois algoritmos são **estáveis**: artistas empatados mantêm a ordem em que a busca os devolveu. Como existem só seis pontuações possíveis (0, 30, 40, 60, 70 e 100), há muitos empates.

## 📊 Resultados do Benchmark (T2)

Insertion Sort ($O(n^2)$) × Merge Sort ($O(n \log n)$) em origens reais (consulta `rock` e catálogo de 553 artistas) e sintéticas, em cinco cenários de entrada. Cada caso tem 1 aquecimento descartado e 10 repetições; a tabela mostra a **mediana em ms** no cenário aleatório. Dados completos em `benchmarks/resultados_t2.csv` e `benchmarks/resumo_t2.md`.

| Origem | n | Insertion (ms) | Merge (ms) |
|---|---:|---:|---:|
| consulta real (`rock`) | 35 | 0.01027 | 0.05944 |
| catálogo real | 100 | 0.01942 | 0.09785 |
| catálogo real | 300 | 0.1525 | 0.3349 |
| catálogo real | 553 | 0.6069 | 0.6637 |
| sintético (faixa ampla) | 500 | 4.455 | 0.8013 |
| sintético (faixa ampla) | 2000 | 84.24 | 3.956 |

**Conclusão:** o Insertion Sort vence em listas pequenas, já ordenadas ou quase ordenadas (menos sobrecarga, melhor caso $O(n)$) e em dados com poucas chaves distintas, como o catálogo real, que tem só 2 (n = 553: 0.61 contra 0.66 ms). Com chaves variadas, o Merge Sort já ganha a partir de n = 100 e chega a ser ~21 vezes mais rápido com n = 2000 (84.24 contra 3.956 ms). Para as consultas reais do projeto a diferença absoluta é de décimos de milissegundo, mas o Merge garante $O(n \log n)$ se o catálogo crescer ou o ranking ganhar mais níveis de pontuação. A análise completa, com metodologia e limitações, está em [`docs/relatorio_t2.md`](docs/relatorio_t2.md); o roteiro do vídeo está em [`docs/roteiro_video_t2.md`](docs/roteiro_video_t2.md).

## 👥 Divisão de Tarefas (T3)

*   **Pedro Araujo Lucena:** BST iterativa (`src/tree/bst.py`), AVL com rotações (`src/tree/avl.py`), registro e construção dos índices (`src/tree/api.py`) e integração no serviço e na CLI (`src/servico.py`, `main.py`).
*   **Felipe Matheus Ribeiro Lopes:** Trie com busca por prefixo (`src/tree/trie.py`), testes cruzados das árvores (`tests/test_arvores_contrato.py`), benchmark reproduzível (`benchmarks/benchmark_arvores.py`), coleta dos resultados, relatório e roteiro do vídeo.

## 🌳 Árvores do índice (T3)

O índice do T1 (lista ordenada de chaves de nome e gênero + busca binária) ganhou três versões em árvore, todas com as mesmas 979 chaves e o mesmo resultado da busca binária:

| Árvore | Busca exata | Para quê |
|---|---|---|
| **BST** (sem balanceamento) | O(h); h = n no pior caso | Mostrar o caso ruim: com chaves inseridas em ordem, vira uma lista. É iterativa, para não estourar a recursão do Python |
| **AVL** | O(log n) | Altura garantida com rotações LL, RR, LR e RL |
| **Trie** | O(m), m = tamanho do termo | Busca exata e **por prefixo** (`--busca prefixo --termo ro`) |

O ranking e a ordenação do T2 continuam iguais; as árvores só trocam a etapa de busca. Na busca por prefixo, o score do T2 (que pontua gênero **igual** ao termo) deixa a maioria dos resultados com 0; isso está registrado como limitação no relatório.

## 📊 Resultados do Benchmark (T3)

Lista ordenada (T1) × BST × AVL × Trie, com as chaves reais (979) e sintéticas (1000, 5000 e 20.000), inseridas em ordem aleatória, ordenada e quase ordenada. Cada caso tem 1 aquecimento descartado e 10 repetições (medianas abaixo). Dados completos em `benchmarks/resultados_t3.csv` e `benchmarks/resumo_t3.md`.

| Caso | Altura BST | Altura AVL | Busca exata BST (µs) | Busca exata AVL (µs) | Construção BST (ms) | Construção AVL (ms) |
|---|---:|---:|---:|---:|---:|---:|
| reais, ordem do JSON | 39 | 12 | 0.86 | 0.64 | 1.95 | 6.70 |
| reais, ordenadas | 979 | 10 | 24.0 | 0.78 | 54.2 | 7.47 |
| 5000 sintéticas, ordenadas | 5000 | 13 | 116.0 | 1.43 | 564.3 | 22.0 |

| Busca por prefixo (µs) | 1 letra | 2 letras | 3 letras |
|---|---:|---:|---:|
| Trie, chaves reais | 120.5 | 19.0 | 8.9 |
| Varredura linear, chaves reais | 47.2 | 30.6 | 29.2 |
| Trie, 20.000 chaves | 1119 | 48.3 | 6.0 |
| Varredura linear, 20.000 chaves | 1861 | 1596 | 1349 |

**Conclusão:** a BST degenera exatamente como a teoria prevê. Com chaves em ordem, ela vira uma lista, e a busca fica cerca de 80 vezes mais lenta que na AVL. A AVL paga mais para construir, mas mantém a altura entre 10 e 17 em todos os casos. A Trie é a estrutura certa para busca por prefixo: com 2 ou 3 letras ela ganha da varredura (de 1,6 a 3,3 vezes nos dados reais, dezenas a centenas de vezes com 20.000 chaves). Com 1 letra, nos dados reais, ela perde, e usa cerca de 8 vezes mais nós que a AVL. A lista ordenada do T1 continua a mais rápida de construir (o `sorted` é feito em C); a vantagem das árvores está em inserir chaves sem reordenar tudo. A análise completa está em [`docs/relatorio_t3.md`](docs/relatorio_t3.md); o roteiro do vídeo está em [`docs/roteiro_video_t3.md`](docs/roteiro_video_t3.md).

## 👥 Divisão de Tarefas (T4)

*   **Pedro Araujo Lucena:** estrutura do grafo em lista de adjacência (`src/graph/grafo.py`), construção do grafo por índice invertido gênero → artistas (`src/graph/api.py`), BFS e caminho mais curto (`src/graph/bfs.py`), integração no serviço (`relacionados` e `caminho_entre` em `src/servico.py`) e na CLI (`--relacionados`, `--profundidade` e `--caminho` em `main.py`).
*   **Felipe Matheus Ribeiro Lopes:** DFS iterativa e componentes conexos (`src/graph/dfs.py`), testes de contrato com os dados reais (`tests/test_grafo_contrato.py`), benchmark reproduzível (`benchmarks/benchmark_grafo.py`), coleta dos resultados, relatório e roteiros dos vídeos.

## 🕸️ Grafo de artistas (T4)

Cada artista é um vértice; dois artistas são vizinhos quando têm pelo menos um gênero em comum, e o peso da aresta é o número de gêneros em comum. O grafo fica em **lista de adjacência** e é construído por um **índice invertido** gênero → artistas, sem comparar todos os pares.

| Algoritmo | Custo | Para quê |
|---|---|---|
| **BFS** | O(V + E) | Artistas relacionados a até N saltos (`--relacionados`) e caminho com menos saltos (`--caminho`) |
| **DFS** (iterativa) | O(V + E) | Componentes conexos: os "nichos" que não se ligam ao resto |

O grafo real tem 553 vértices, 15.358 arestas e 9 componentes. O maior componente tem 540 artistas, e dentro dele dois artistas quaisquer estão a no máximo 5 saltos (2,3 em média). Os 13 artistas de fora têm gêneros que só eles usam, como `samba pagode`, que não se liga a `samba`.

## 📊 Resultados do Benchmark (T4)

Construção ingênua (todos os pares) × índice invertido, e BFS × DFS, nos dados reais e em grafos sintéticos de 1000 e 2000 artistas: **concentrado** (poucos gêneros muito populares, grafo denso) e **disperso** (muitos gêneros, grafo esparso). Cada caso tem 1 aquecimento descartado e 10 repetições (medianas abaixo). Dados completos em `benchmarks/resultados_t4.csv` e `benchmarks/resumo_t4.md`.

| Caso | Arestas | Construção: pares (ms) | Construção: índice (ms) | BFS (µs/origem) | DFS (µs/origem) |
|---|---:|---:|---:|---:|---:|
| real, 553 | 15.358 | 27.5 | 7.6 | 1048 | 1770 |
| disperso, 2000 | 9.148 | 523.3 | 15.6 | 2488 | 3360 |
| concentrado, 2000 | 604.954 | 987.6 | 525.2 | 49.820 | 97.370 |

**Conclusão:** o índice invertido só examina os pares que viram aresta. Por isso ele é 33 vezes mais rápido no grafo esparso, 3,6 vezes nos dados reais e menos de 2 vezes no grafo denso, onde quase todo par vira aresta. BFS e DFS são O(V + E), e o tempo acompanha o número de arestas, não o de vértices. A BFS foi de 1,4 a 2 vezes mais rápida, porque marca o vértice ao enfileirar, enquanto a DFS, para manter a ordem da versão recursiva, pode empilhar o mesmo vértice várias vezes. A análise completa está em [`docs/relatorio_t4.md`](docs/relatorio_t4.md); os roteiros dos vídeos estão em [`docs/roteiros_videos.md`](docs/roteiros_videos.md).

## Integrantes

- [Felipe Matheus Ribeiro Lopes]
- [Pedro Araujo Lucena]
