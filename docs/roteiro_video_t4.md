# Roteiro do vídeo T4 (≈ 7 minutos)

**Formato:** terminal legível (fonte grande) e os dois falando, como no T3. Nada de ler código linha por linha.
**Antes de gravar:** `git pull` na `main` depois do PR do Felipe. Os números abaixo vêm de `benchmarks/resumo_t4.md`. A versão resumida, com o que mostrar em cada bloco, está em `docs/roteiros_videos.md`.

| Tempo | Quem | Conteúdo |
|---|---|---|
| 0:00–0:40 | Pedro | Da busca por termo ao grafo de artistas |
| 0:40–1:50 | Pedro | Modelo do grafo, lista de adjacência e índice invertido |
| 1:50–2:50 | Pedro | BFS: relacionados e caminho mínimo, com demonstração |
| 2:50–3:50 | Felipe | DFS iterativa e componentes conexos, com demonstração |
| 3:50–5:50 | Felipe | Metodologia e resultados do benchmark |
| 5:50–7:00 | Felipe | Conclusão, limitações e encerramento do semestre |

## 0:00–0:40 · Pedro: do T3 ao T4

> "Até o T3, o motor respondia: quais artistas combinam com este termo? No T4 a pergunta é outra: quais artistas se parecem com este, e como ir de um artista a outro? Para isso, os 553 artistas viraram os vértices de um grafo, ligados quando têm um gênero em comum."

## 0:40–1:50 · Pedro: o grafo

Desenhar três artistas: A (`rock`, `pop`), B (`pop`, `jazz`) e C (`jazz`). Arestas A–B (peso 1, `pop`) e B–C (peso 1, `jazz`). A e C não se ligam.

> "O grafo não é direcionado, e o peso da aresta é o número de gêneros em comum. Guardamos em lista de adjacência: cada artista aponta para um dicionário de vizinhos e pesos. Uma matriz teria 553 ao quadrado, uns 306 mil espaços, para guardar 15 mil arestas. Para construir, não comparo todos os pares. Uso um índice gênero → artistas, a mesma ideia de índice que vem desde o T1: cada artista novo só é comparado com os artistas anteriores que estão nos gêneros dele."

## 1:50–2:50 · Pedro: BFS e demonstração

```bash
python main.py --relacionados "Astrud Gilberto" --limite 5
python main.py --caminho "Bungle" "Bicho de Pé"
```

> "A BFS anda em camadas, com uma fila: primeiro os vizinhos, depois os vizinhos dos vizinhos. Nos relacionados, quem tem mais gêneros em comum vem primeiro: o Tom Jobim divide seis gêneros com a Astrud Gilberto. E como a BFS anda em camadas, a primeira vez que ela chega ao destino é pelo menor número de saltos. Bungle, que é drum and bass, e Bicho de Pé, que é forró universitário, estão a 5 saltos, um dos caminhos mais longos do grafo: drum and bass, eletrônico, samba, pagode, forró."

## 2:50–3:50 · Felipe: DFS e componentes

Desenhar um grafo com dois componentes e um vértice isolado. Depois:

```bash
python main.py --relacionados "Dudu Nobre"
```

> "A DFS vai o mais fundo possível antes de voltar. Fiz a DFS iterativa, com pilha, pelo mesmo motivo da BST do T3: num grafo em forma de caminho, a recursão estouraria o limite do Python. Os vizinhos são empilhados ao contrário, para sair na mesma ordem da DFS recursiva, e um teste confere isso. Com ela eu acho os componentes conexos: começo uma DFS em cada artista ainda não visitado, e cada DFS descobre um componente inteiro."

> "No nosso grafo são 9 componentes. Um tem 540 dos 553 artistas. Os outros são nichos: 5 artistas de brega funk, uma dupla de horror punk e 6 isolados, como o Dudu Nobre: o único gênero dele é `samba pagode`, que não se liga a `samba`. Isso mostra o limite de ligar por gênero exato."

## 3:50–5:50 · Felipe: metodologia e resultados

> "No benchmark, comparei as duas formas de construir o grafo, a ingênua, com todos os pares, e a por índice invertido, e comparei BFS com DFS. Usei os dados reais e dois cenários sintéticos com 1000 e 2000 artistas: um concentrado, com poucos gêneros muito populares, e um disperso, com muitos gêneros. Antes de medir, o script confere que as duas construções geram as mesmas arestas e pesos, e que BFS e DFS alcançam os mesmos artistas. Cada caso tem um aquecimento e 10 repetições, e uso a mediana. Os testes de contrato também comparam a BFS do Pedro com uma referência sem fila, nos 553 artistas."

| Caso | Arestas | Todos os pares (ms) | Índice invertido (ms) | BFS (µs) | DFS (µs) |
|---|---:|---:|---:|---:|---:|
| real, 553 | 15.358 | 27,5 | 7,6 | 1.048 | 1.770 |
| disperso, 2000 | 9.148 | 523,3 | 15,6 | 2.488 | 3.360 |
| concentrado, 2000 | 604.954 | 987,6 | 525,2 | 49.820 | 97.370 |

> "No disperso, o índice é 33 vezes mais rápido, porque quase nenhum par tem gênero em comum, e o ingênuo testa todos assim mesmo. No concentrado, quase todo par vira aresta, e o ganho cai para menos de 2 vezes. Os dados reais ficam no meio, com 3,6 vezes. Nos percursos, o que pesa é o número de arestas, não o de vértices: é O(V + E). E a BFS foi de 1,4 a 2 vezes mais rápida que a minha DFS. Para manter a ordem da versão recursiva, a DFS marca o vértice só quando ele sai da pilha, e pode empilhar o mesmo vértice várias vezes. A BFS marca ao enfileirar, e cada vértice entra uma vez."

## 5:50–7:00 · Felipe: conclusão

> "O grafo real é um mundo pequeno: dentro do componente principal, dois artistas estão a no máximo 5 saltos, em média 2,3. Isso acontece por causa de artistas hub: a Astrud Gilberto tem 197 vizinhos, mais de um terço do catálogo. Por isso os relacionados úteis são os vizinhos diretos, ordenados pelo peso. Limitações: uma máquina só, gêneros sintéticos que só aproximam os reais, um peso que não considera quão comum é cada gênero e um caminho que conta saltos, não afinidade. Divisão: o Pedro fez o grafo, o índice invertido, a BFS e a integração. Eu fiz a DFS, os componentes, os testes de contrato, o benchmark e a análise. Fechamos o semestre com quatro estruturas sobre a mesma base: busca, ordenação, árvores e grafos."
