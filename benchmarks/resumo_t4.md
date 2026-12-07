# Resumo do benchmark T4 — grafo de artistas por gênero em comum

Gerado a partir de `resultados_t4.csv`. Revisão do código: `c24d312e9b45097f6875ce90ef68e394f3aee408` (árvore limpa). Dataset SHA-256: `3af823fd32faf392d7cda1771937c829bb0de3e98179266ce0beaa4679f89825`.
Repetições por caso: 10 (mais 1 aquecimento descartado). Valores: mediana e, entre parênteses, IQR (Q3 − Q1, quartis inclusivos). `n` = número de artistas (vértices). — = não medido no caso.

## Estatísticas do grafo

| Origem | n | Cenário | vertices | arestas | densidade | grau_medio | grau_max | componentes | maior_componente | isolados |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| real | 553 | original | 553 | 15358 | 0.1006 | 55.54 | 197 | 9 | 540 | 6 |
| sintetico | 1000 | concentrado | 1000 | 182789 | 0.3659 | 365.6 | 770 | 1 | 1000 | 0 |
| sintetico | 1000 | disperso | 1000 | 4187 | 0.008382 | 8.374 | 29 | 12 | 988 | 10 |
| sintetico | 2000 | concentrado | 2000 | 604954 | 0.3026 | 605 | 1354 | 1 | 2000 | 0 |
| sintetico | 2000 | disperso | 2000 | 9148 | 0.004576 | 9.148 | 26 | 23 | 1977 | 21 |

## Construção do grafo (ms)

| Origem | n | Cenário | pares | indice_invertido |
|---|---:|---|---:|---:|
| real | 553 | original | 27.47 (1.299) | 7.647 (0.4524) |
| sintetico | 1000 | concentrado | 139.8 (0.7632) | 87.8 (0.9104) |
| sintetico | 1000 | disperso | 64.23 (0.3142) | 3.428 (0.05163) |
| sintetico | 2000 | concentrado | 987.6 (487.8) | 525.2 (240.7) |
| sintetico | 2000 | disperso | 523.3 (10.4) | 15.63 (1.993) |

## Percurso completo (µs por origem, 20 origens)

| Origem | n | Cenário | bfs | dfs |
|---|---:|---|---:|---:|
| real | 553 | original | 1048 (93.94) | 1770 (331.3) |
| sintetico | 1000 | concentrado | 1.023e+04 (226.8) | 1.837e+04 (281) |
| sintetico | 1000 | disperso | 540.7 (1.792) | 765.3 (4.026) |
| sintetico | 2000 | concentrado | 4.982e+04 (3.019e+04) | 9.737e+04 (5.12e+04) |
| sintetico | 2000 | disperso | 2488 (235.9) | 3360 (260) |

## Componentes conexos (ms)

| Origem | n | Cenário | dfs |
|---|---:|---|---:|
| real | 553 | original | 1.757 (0.07518) |
| sintetico | 1000 | concentrado | 18.4 (0.2753) |
| sintetico | 1000 | disperso | 0.8665 (0.01229) |
| sintetico | 2000 | concentrado | 110 (42.38) |
| sintetico | 2000 | disperso | 3.674 (0.3015) |
