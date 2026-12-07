# Roteiros dos vídeos T2, T3 e T4

Três vídeos de **6 a 7 minutos** cada (no máximo 8). Cada bloco diz **quem fala**, **o que aparece na tela** e **os pontos da fala**. Não é para ler palavra por palavra: os pontos são o mínimo que precisa ser dito. As falas completas estão em `docs/roteiro_video_t2.md`, `docs/roteiro_video_t3.md` e `docs/roteiro_video_t4.md`.

## Preparação (vale para os três)

- `git checkout main && git pull`. Rode `python -m unittest discover -s tests` uma vez antes de gravar.
- Terminal com fonte grande (18 pt ou mais) e tema claro. Deixe os comandos de cada vídeo prontos num arquivo e copie um por vez.
- Abra no editor, em abas: o relatório da etapa (`docs/relatorio_tN.md`) e o resumo do benchmark (`benchmarks/resumo_tN.md`).
- Os desenhos (lista sendo ordenada, árvore, grafo) podem ser feitos no papel, com a câmera do celular, ou num slide com caixas. Não precisam ser bonitos, só legíveis.
- Gravem os dois juntos numa chamada (Meet, Discord) com gravação de tela, passando o compartilhamento de tela quando trocar quem fala. Se não der, cada um grava os seus blocos e depois vocês juntam na ordem.
- Os vídeos estão nesta pasta do Drive, com o link também no README (seção "Links dos vídeos de entrega"): https://drive.google.com/drive/u/0/folders/1k91oLPzKV4xaQVdamxQyrzdrCeeUo4k3

---

## Vídeo T2: Ordenação (≈ 6 min 30)

| Tempo | Quem | Na tela | Pontos da fala |
|---|---|---|---|
| 0:00–0:40 | Pedro | README, tabela das entregas | O T1 dizia **quais** artistas combinam (busca sequencial × binária, 553 artistas do MusicBrainz). O T2 diz **em que ordem** mostrá-los: um score de relevância e dois algoritmos de ordenação implementados por nós. |
| 0:40–1:40 | Pedro | Tabela fictícia a–f de `docs/relatorio_t2.md` (avisar que é fictícia) | Nome igual = 60, nome contém = 30, gênero igual = +40. A chave de ordenação é `-score`. Só existem 6 scores possíveis, então **empate é a regra** (os 35 de `rock` têm todos 40). Por isso os dois algoritmos precisam ser **estáveis**. |
| 1:40–2:40 | Pedro | Desenho: `[-40, -100, -70]` virando `[-100, -70, -40]`; depois `src/sort/insertion.py` por 10 s | Insertion Sort: a parte da esquerda já está ordenada, e cada item novo desloca para a direita só quem é **estritamente maior**. É isso que garante a estabilidade. Melhor caso O(n) (já ordenado ou tudo empatado), pior e médio O(n²). |
| 2:40–3:40 | Felipe | Desenho: `a(-40) b(-40) c(-100) \| d(-40) e(-100) f(-40)` → `c e a b d f`; depois `src/sort/merge.py` por 10 s | Merge Sort: divide ao meio, ordena cada metade e intercala. **No empate, tira primeiro da esquerda**, e por isso ele é estável. log n níveis × n por nível = O(n log n) em qualquer caso, com O(n) de memória extra. Os testes cruzados comparam as duas saídas item a item. |
| 3:40–4:20 | Pedro | Terminal: `python main.py --termo rock --algoritmo insertion --limite 5`, depois com `merge`, depois `--termo samba --limite 3` | Mesma busca, mesmos 35 artistas, **mesma ordem** nos dois algoritmos, inclusive nos empates. Em `samba`, `Os Originais do Samba` (70) aparece na frente dos que têm 40. |
| 4:20–5:50 | Felipe | `benchmarks/resumo_t2.md`, tabela do cenário aleatório (abaixo) | Mesma lista para os dois algoritmos; o cronômetro mede só a ordenação; 1 aquecimento + 10 repetições, com mediana e IQR. Dados reais e sintéticos (100, 500 e 2000 itens), cinco ordens iniciais, 1000 medições. **Merge ganha a partir de 100 itens e chega a 21× em 2000. Insertion ganha nos dados reais**, que são pequenos e quase todos empatados (perto do melhor caso). |
| 5:50–6:30 | Felipe | Relatório, seção de conclusão | Não há vencedor absoluto. Nas consultas reais a diferença é de centésimos de ms. O Merge garante O(n log n) se o catálogo crescer. Limitações: uma máquina só, poucos scores, memória só na teoria. Divisão: Pedro fez ranking, Insertion e CLI; Felipe fez Merge, testes cruzados, benchmark e análise. Próximo passo: o índice vira árvore. |

Tabela para mostrar (mediana em ms, cenário aleatório):

| Origem | n | Insertion | Merge |
|---|---:|---:|---:|
| consulta real (`rock`) | 35 | 0.010 | 0.059 |
| catálogo real | 553 | 0.61 | 0.66 |
| sintético | 500 | 4.46 | 0.80 |
| sintético | 2000 | 84.2 | 3.96 |

---

## Vídeo T3: Árvores (≈ 7 min)

| Tempo | Quem | Na tela | Pontos da fala |
|---|---|---|---|
| 0:00–0:40 | Pedro | README, seção do T3 | O índice do T1 é uma lista ordenada de 979 chaves (nome + gêneros) com busca binária. Dois limites: inserir exige reordenar, e só acha a chave **inteira**. O T3 troca o índice por BST, AVL e Trie; ranking e ordenação do T2 continuam iguais. |
| 0:40–1:40 | Pedro | Desenho: `a, b, c` inseridos em ordem numa BST, virando uma "escada" | BST: menor à esquerda, maior à direita. Com chaves em ordem ela **vira uma lista**, e o nosso JSON já vem ordenado por nome. Com as 979 chaves em ordem, altura 979. Por isso a BST é **iterativa**: a recursão passaria do limite de 1000 do Python. |
| 1:40–2:40 | Pedro | Desenho: rotação RR (`a → b → c` vira `b` com filhos `a` e `c`); `src/tree/avl.py` por 10 s | AVL: cada nó guarda a altura. Se um lado fica 2 níveis mais alto, uma rotação corrige. LL e RR com uma rotação, LR e RL com duas. Com as mesmas 979 chaves em ordem: **altura 10**. |
| 2:40–3:40 | Felipe | Desenho: `rap`, `rap metal`, `rock` numa Trie (`r` → `a` / `o`) | Trie: um nível por caractere, e prefixos comuns compartilham o caminho. Busca em O(m), o tamanho do termo, sem depender de n. Novidade: **busca por prefixo**, que desce até o prefixo e recolhe a subárvore. Os filhos ficam em ordem alfabética por inserção, sem `sorted`. Custo: **7768 nós** contra 979 da AVL. |
| 3:40–4:30 | Pedro | Terminal: `python main.py --termo rock --busca binaria --limite 3`, depois `--busca avl`, depois `python main.py --termo ro --busca prefixo --limite 3` | Binária e AVL: mesmos 35 artistas, mesma ordem (os testes cruzados conferem as 979 chaves). Prefixo `ro`: 56 artistas (`Roberto Menescal`, `Roberto Trevizan`...). Limitação: quase todos aparecem com score 0 ou 30, porque o ranking do T2 não pontua prefixo. |
| 4:30–6:15 | Felipe | `benchmarks/resumo_t3.md`, as duas tabelas abaixo | Mesmas chaves e mesmas consultas para as 4 estruturas; reais (979) e sintéticas (1000, 5000 e 20.000), em ordem aleatória, ordenada e quase ordenada; validação antes de medir; 1674 medições. **BST com chaves em ordem: ~80× mais lenta que a AVL.** A AVL fica com altura entre 10 e 17 sempre. **Trie ganha com prefixo de 2 ou 3 letras; com 1 letra, nos dados reais, perde** (uma letra pega boa parte do índice). |
| 6:15–7:00 | Felipe | Relatório, seção de discussão | A BST sozinha não serve para os nossos dados; a AVL garante a altura; a Trie é a estrutura certa para prefixo. A lista do T1 ainda é a mais rápida de **construir** (`sorted` em C). A vantagem das árvores é inserir sem reordenar. Divisão: Pedro fez BST, AVL e integração; Felipe fez Trie, testes cruzados, benchmark e análise. No T4, as chaves de gênero viram arestas. |

Tabelas para mostrar:

| Caso | Altura BST | Altura AVL | Busca BST (µs) | Busca AVL (µs) |
|---|---:|---:|---:|---:|
| reais, ordem do JSON | 39 | 12 | 0.86 | 0.64 |
| reais, ordenadas | 979 | 10 | 24.0 | 0.78 |
| 5000 sintéticas, ordenadas | 5000 | 13 | 116.0 | 1.43 |

| Prefixo (µs) | 1 letra | 2 letras | 3 letras |
|---|---:|---:|---:|
| Trie, reais | 120.5 | 19.0 | 8.9 |
| Varredura, reais | 47.2 | 30.6 | 29.2 |
| Trie, 20.000 | 1119 | 48.3 | 6.0 |
| Varredura, 20.000 | 1861 | 1596 | 1349 |

---

## Vídeo T4: Grafos (≈ 7 min)

| Tempo | Quem | Na tela | Pontos da fala |
|---|---|---|---|
| 0:00–0:40 | Pedro | README, seção "Grafo de artistas (T4)" | Até o T3, a pergunta era **quais artistas combinam com um termo**. No T4: **quem se parece com este artista** e **como ir de um a outro**. Os 553 artistas viram vértices, ligados quando têm gênero em comum. |
| 0:40–1:50 | Pedro | Desenho: A (`rock`, `pop`) – B (`pop`, `jazz`) – C (`jazz`), pesos 1; depois `src/graph/api.py` por 10 s | Grafo não direcionado; **peso = nº de gêneros em comum**. Lista de adjacência (dicionário de vizinhos → peso): uma matriz teria 306 mil células para 15 mil arestas. Construção por **índice invertido** gênero → artistas: cada artista só é comparado com quem divide gênero com ele. |
| 1:50–2:50 | Pedro | Terminal: `python main.py --relacionados "Astrud Gilberto" --limite 5`, depois `python main.py --caminho "Bungle" "Bicho de Pé"` | BFS anda **em camadas**, com fila. Relacionados ordenados pelo peso: Tom Jobim divide 6 gêneros com Astrud. Por andar em camadas, a 1ª vez que chega ao destino é pelo **menor nº de saltos**: Bungle → Bicho de Pé = 5 saltos (drum and bass → eletrônico → samba → pagode → forró), um dos caminhos mais longos do grafo. |
| 2:50–3:50 | Felipe | Desenho: dois componentes + um vértice isolado; depois `python main.py --relacionados "Dudu Nobre"` | DFS vai fundo antes de voltar. **Iterativa**, com pilha (como a BST do T3, para não estourar a recursão); vizinhos empilhados ao contrário, para manter a ordem da recursiva (há teste). Componentes: uma DFS por artista não visitado. **9 componentes**: 540 artistas num só; nichos de brega funk (5) e horror punk (2); 6 isolados, como Dudu Nobre (`samba pagode` não liga com `samba`). |
| 3:50–5:50 | Felipe | `benchmarks/resumo_t4.md`; tabela abaixo | Construção ingênua × índice; BFS × DFS. Reais + sintéticos de 1000 e 2000 artistas, **concentrado** (denso) e **disperso** (esparso). Validação antes de medir; 1 aquecimento + 10 repetições, com mediana. **Índice: 33× no esparso, 3,6× nos reais, < 2× no denso** (lá quase todo par vira aresta). Percurso acompanha **E**, não V. **BFS 1,4–2× mais rápida que DFS**: a DFS marca ao desempilhar (para manter a ordem) e empilha vértices repetidos; a BFS marca ao enfileirar. |
| 5:50–7:00 | Felipe | Relatório, seções 8 e 9 | **Mundo pequeno**: no componente principal, no máximo 5 saltos (2,3 em média), por causa de hubs (Astrud Gilberto: 197 vizinhos). Limitações: uma máquina, sintéticos aproximados, peso ignora popularidade do gênero, caminho conta saltos e não afinidade. Divisão: Pedro fez grafo, índice, BFS e CLI; Felipe fez DFS, componentes, testes de contrato, benchmark e análise. Encerramento: busca, ordenação, árvores e grafos sobre a mesma base. |

Tabela para mostrar:

| Caso | Arestas | Pares (ms) | Índice (ms) | BFS (µs) | DFS (µs) |
|---|---:|---:|---:|---:|---:|
| real, 553 | 15.358 | 27.5 | 7.6 | 1048 | 1770 |
| disperso, 2000 | 9.148 | 523.3 | 15.6 | 2488 | 3360 |
| concentrado, 2000 | 604.954 | 987.6 | 525.2 | 49.820 | 97.370 |

---

## Checklist depois de gravar

- [x] Subir os três vídeos para a pasta do Drive: https://drive.google.com/drive/u/0/folders/1k91oLPzKV4xaQVdamxQyrzdrCeeUo4k3
- [x] Colocar o link no README, na seção "Links dos vídeos de entrega".
- [ ] Conferir que cada vídeo ficou entre 5 e 8 minutos e que os dois falam em todos.
