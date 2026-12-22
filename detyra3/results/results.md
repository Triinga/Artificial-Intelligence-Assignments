# Rezultatet – MiniMax dhe Alpha-Beta

Gjeneruar nga `python run_experiments.py` (Python 3.13.18). Koha është mediana e 3 ekzekutimeve dhe varet nga kompjuteri; numri i nyjeve jo. Vlera është në ushtarë, nga këndvështrimi i të bardhit (+ = më mirë i bardhi).

## White to Move

### Tabela e krahasimit

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move |
|:---:|:---:|:---:|:---:|:---:|
| **1** | MiniMax | 9 | 1.5 | Qxd5 |
| **1** | Alpha-Beta | 9 | 1.4 | Qxd5 |
| **2** | MiniMax | 214 | 33.4 | Qxd5 |
| **2** | Alpha-Beta | 25 | 1.7 | Qxd5 |
| **3** | MiniMax | 4,547 | 544.5 | Qxd5 |
| **3** | Alpha-Beta | 140 | 11.8 | Qxd5 |
| **4** | MiniMax | 109,986 | 13,054.6 | Qxd5 |
| **4** | Alpha-Beta | 524 | 43.7 | Qxd5 |

### Evaluation Score dhe Principal Variation

Për thellësitë 1–4 janë identike te të dy algoritmet; 5 dhe 6 vetëm me Alpha-Beta.

| Depth | Best Move | Score | Principal Variation | Nodes (AB) | Time (AB, ms) |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | Qxd5 | +9.99 | 1. Qxd5 | 9 | 1.4 |
| 2 | Qxd5 | +10.01 | 1. Qxd5 f6 | 25 | 1.7 |
| 3 | Qxd5 | +10.21 | 1. Qxd5 f6 2. f4 | 140 | 11.8 |
| 4 | Qxd5 | +10.12 | 1. Qxd5 f5 2. f4 Kh7 | 524 | 43.7 |
| 5 | Qxd5 | +11.30 | 1. Qxd5 f6 2. Qe6 Kh8 3. Qxf6+ | 5,518 | 428.2 |
| 6 | Qxd5 | +10.19 | 1. Qxd5 f5 2. f4 Kh6 3. Qe6 Kh7 | 13,225 | 988.3 |

### Përmirësimi nga Alpha-Beta

| Depth | Nyje të kursyera | Nyje MM / AB | Kohë MM / AB | Ndërprerje (cutoffs) |
|:---:|:---:|:---:|:---:|:---:|
| 1 | 0.0% | 1.0× | 1.1× | 0 |
| 2 | 88.3% | 8.6× | 19.3× | 7 |
| 3 | 96.9% | 32.5× | 46.2× | 13 |
| 4 | 99.5% | 209.9× | 298.6× | 149 |

### Ndikimi i renditjes së lëvizjeve

| Depth | MiniMax | Alpha-Beta pa renditje | Alpha-Beta me renditje |
|:---:|:---:|:---:|:---:|
| 1 | 9 | 9 | 9 |
| 2 | 214 | 25 | 25 |
| 3 | 4,547 | 271 | 140 |
| 4 | 109,986 | 849 | 524 |
| 5 | – | 10,470 | 5,518 |

## Black to Move

### Tabela e krahasimit

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move |
|:---:|:---:|:---:|:---:|:---:|
| **1** | MiniMax | 29 | 4.6 | Qxf3+ |
| **1** | Alpha-Beta | 29 | 4.8 | Qxf3+ |
| **2** | MiniMax | 508 | 87.6 | Qxd4 |
| **2** | Alpha-Beta | 85 | 10.4 | Qxd4 |
| **3** | MiniMax | 12,720 | 1,773.8 | Qxd4 |
| **3** | Alpha-Beta | 646 | 91.4 | Qxd4 |
| **4** | MiniMax | 289,748 | 36,563.0 | Qxd4 |
| **4** | Alpha-Beta | 3,370 | 429.7 | Qxd4 |

### Evaluation Score dhe Principal Variation

Për thellësitë 1–4 janë identike te të dy algoritmet; 5 dhe 6 vetëm me Alpha-Beta.

| Depth | Best Move | Score | Principal Variation | Nodes (AB) | Time (AB, ms) |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | Qxf3+ | -9.29 | 1... Qxf3+ | 29 | 4.8 |
| 2 | Qxd4 | +0.00 | 1... Qxd4 2. Qxf7+ | 85 | 10.4 |
| 3 | Qxd4 | -2.95 | 1... Qxd4 2. Kg3 Qxf2+ | 646 | 91.4 |
| 4 | Qxd4 | -1.11 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 | 3,370 | 429.7 |
| 5 | Qxd4 | -2.96 | 1... Qxd4 2. Kh2 g5 3. Qf5 Qxf2+ | 25,032 | 3,205.5 |
| 6 | Qxd4 | -1.10 | 1... Qxd4 2. Kg3 Qf6 3. Qxf6+ Kxf6 4. f4 | 140,899 | 15,995.1 |

### Përmirësimi nga Alpha-Beta

| Depth | Nyje të kursyera | Nyje MM / AB | Kohë MM / AB | Ndërprerje (cutoffs) |
|:---:|:---:|:---:|:---:|:---:|
| 1 | 0.0% | 1.0× | 1.0× | 0 |
| 2 | 83.3% | 6.0× | 8.5× | 26 |
| 3 | 94.9% | 19.7× | 19.4× | 53 |
| 4 | 98.8% | 86.0× | 85.1× | 741 |

### Ndikimi i renditjes së lëvizjeve

| Depth | MiniMax | Alpha-Beta pa renditje | Alpha-Beta me renditje |
|:---:|:---:|:---:|:---:|
| 1 | 29 | 29 | 29 |
| 2 | 508 | 195 | 85 |
| 3 | 12,720 | 2,645 | 646 |
| 4 | 289,748 | 18,797 | 3,370 |
| 5 | – | 215,285 | 25,032 |
