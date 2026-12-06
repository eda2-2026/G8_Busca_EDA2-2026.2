# Roteiro do vídeo T4 (5 minutos)

**Formato:** terminal legível (fonte grande) e os dois falando, como no T3. Nada de ler código linha por linha.
**Antes de gravar:** faça `git pull` na `main` depois dos dois PRs. Os números abaixo vêm de `benchmarks/resumo_t4.md`. _Rascunho: os tempos são do ensaio e devem ser conferidos depois da coleta final; os números do grafo real não mudam._

| Tempo | Quem | Conteúdo |
|---|---|---|
| 0:00–0:30 | Pedro | Da busca por termo ao grafo de artistas |
| 0:30–1:30 | Pedro | Modelo do grafo, lista de adjacência e índice invertido |
| 1:30–2:15 | Pedro | BFS: relacionados e caminho mínimo, com demonstração |
| 2:15–3:00 | Felipe | DFS iterativa e componentes conexos |
| 3:00–4:20 | Felipe | Metodologia e resultados do benchmark |
| 4:20–5:00 | Felipe | Conclusão, limitações e encerramento do semestre |

## 0:00–0:30 · Pedro: do T3 ao T4

> "Até o T3, o motor respondia: quais artistas combinam com este termo? No T4 a pergunta é outra: quais artistas se parecem com este, e como ir de um artista a outro? Para isso, os 553 artistas viraram os vértices de um grafo, ligados quando têm um gênero em comum."

## 0:30–1:30 · Pedro: o grafo

Desenhar três artistas: A (`rock`, `pop`), B (`pop`, `jazz`) e C (`jazz`). Arestas A–B (peso 1, `pop`) e B–C (peso 1, `jazz`). A e C não se ligam.

> "O grafo não é direcionado, e o peso da aresta é o número de gêneros em comum. Guardamos em lista de adjacência: cada artista aponta para um dicionário de vizinhos e pesos. Uma matriz teria 553 ao quadrado, uns 306 mil espaços, para guardar 15 mil arestas. Para construir, não comparo todos os pares: monto o índice gênero → artistas, o mesmo índice que vem desde o T1, e só ligo artistas que estão no mesmo gênero."

## 1:30–2:15 · Pedro: BFS e demonstração

```bash
python main.py --relacionados "Astrud Gilberto" --limite 5
python main.py --caminho "Bungle" "Bicho de Pé"
```

> "A BFS anda em camadas: primeiro os vizinhos, depois os vizinhos dos vizinhos. Por isso, a primeira vez que ela chega ao destino é pelo menor número de saltos. Bungle, que é drum and bass, e Bicho de Pé, que é forró universitário, são o par mais distante do grafo: 5 saltos."

_Conferir a saída real da CLI do Pedro e ajustar a fala._

## 2:15–3:00 · Felipe: DFS e componentes

Desenhar um grafo com dois componentes e um vértice isolado.

> "A DFS vai o mais fundo possível antes de voltar. Fiz a DFS iterativa, com pilha, pelo mesmo motivo da BST do T3: num grafo em forma de caminho, a versão recursiva estouraria o limite de recursão do Python. Os vizinhos são empilhados ao contrário, para sair na mesma ordem da DFS recursiva, e um teste confere isso. Com ela, acho os componentes conexos: começo uma DFS em cada artista ainda não visitado, e cada DFS descobre um componente inteiro."

> "No nosso grafo são 9 componentes. Um deles tem 540 dos 553 artistas. Os outros são nichos: 5 artistas de brega funk, uma dupla de horror punk e 6 isolados, como o Dudu Nobre, cujo único gênero é `samba pagode`, que não se liga a `samba`. Isso mostra o limite de ligar por gênero exato."

## 3:00–4:20 · Felipe: metodologia e resultados

> "No benchmark, comparei as duas formas de construir o grafo, a ingênua, com todos os pares, e a por índice invertido, e comparei BFS com DFS. Usei os dados reais e dois cenários sintéticos com 1000 e 2000 artistas: um concentrado, com poucos gêneros muito populares, e um disperso, com muitos gêneros. Antes de medir, o script confere que as duas construções geram exatamente as mesmas arestas e pesos. Cada caso tem um aquecimento e 10 repetições, e uso a mediana."

| Caso | Arestas | Todos os pares (ms) | Índice invertido (ms) |
|---|---:|---:|---:|
| real, 553 | 15.358 | 50,3 | 16,1 |
| disperso, 2000 | 9.148 | 510,5 | 16,0 |
| concentrado, 2000 | 605.000 | 959,0 | 730,2 |

> "No disperso, o índice é 32 vezes mais rápido, porque quase nenhum par tem gênero em comum, e o ingênuo testa todos assim mesmo. No concentrado, um gênero aparece em quase metade dos artistas, quase todo par vira aresta, e o ganho cai para 1,3 vezes. Os dados reais ficam no meio, com 3 vezes. Nos percursos, o tempo acompanha O(V + E): o que pesa é o número de arestas."

_Acrescentar a comparação BFS × DFS depois da coleta final._

## 4:20–5:00 · Felipe: conclusão

> "O grafo real é um mundo pequeno: dentro do componente principal, dois artistas estão a no máximo 5 saltos, em média 2,3. Isso acontece por causa de artistas hub: a Astrud Gilberto tem 197 vizinhos. Limitações: uma máquina só, gêneros sintéticos que só aproximam os reais, e um peso que não considera quão comum é cada gênero. Divisão: o Pedro fez o grafo, a BFS e a integração. Eu fiz a DFS, os componentes, os testes de contrato, o benchmark e a análise. Fechamos o semestre com quatro estruturas sobre a mesma base: busca, ordenação, árvores e grafos."
