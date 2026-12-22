# Detyra 3 – MiniMax dhe Alpha-Beta Pruning në shah (afati 24.12.2026)

Kërkesat zyrtare: [Detyra3.md](https://github.com/adrianymeri/Artificial-Intelligence-2026/blob/main/Detyra3.md)

**Rezultati kryesor**

| Skenari | Lëvizja optimale | Vlera (thellësia 6) | Pse |
|---|:---:|:---:|---|
| White to Move | **Qxd5** | +10.19 | mbretëresha e zezë në d5 është e pambrojtur |
| Black to Move | **Qxd4** | −1.10 | fiton një ushtar; mbretëresha në d4 nuk mund të kapet |

Në thellësinë 4 Alpha-Beta jep saktësisht të njëjtin rezultat si MiniMax, me **99.5%** (i bardhi) dhe
**98.8%** (i ziu) më pak nyje.

## 1. Modelimi i lojës

| | |
|---|---|
| **Gjendja** | pozicioni në tabelë dhe lojtari që ka radhën (`chess.Board`) |
| **Gjendja fillestare** | `8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8`, me radhën `w` ose `b` |
| **Lojtarët** | i bardhi = **MAX**, i ziu = **MIN** |
| **Veprimet** | lëvizjet e lejuara sipas rregullave të shahut |
| **Gjendjet terminale** | mat ose pat (s'ka lëvizje të lejuara) |
| **Utility** | mat: ±(100 000 − ply), pat: 0 |
| **Ndalimi** | në thellësinë *d* pozicioni vlerësohet me Evaluation Function |

Pema e plotë e shahut është shumë e madhe, prandaj kërkimi ndalet në thellësinë *d* (*depth-limited
search*). Thellësia matet në **ply**: një lëvizje e njërit lojtar. Zbritja `− ply` te mati bën që
programi të zgjedhë matin më të shpejtë.

MiniMax, Alpha-Beta dhe funksioni i vlerësimit janë shkruar nga zero. Libraria
[`chess`](https://python-chess.readthedocs.io) përdoret vetëm për rregullat: lëvizjet e lejuara, shahun
dhe notacionin.

## 2. Algoritmet (`search.py`)

### MiniMax

```text
minimax(s, d) = utility(s)                              nëse s është mat ose pat
              = evaluate(s)                             nëse d = 0
              = max { minimax(s', d-1) : s' pasardhës }   nëse e ka radhën MAX
              = min { minimax(s', d-1) : s' pasardhës }   nëse e ka radhën MIN
```

Viziton të gjithë pemën: koha O(b^d), memoria O(b·d), ku b është faktori i degëzimit.

### Alpha-Beta

I njëjti kërkim, me dy kufij që barten poshtë në pemë:
* **α** – vlera më e mirë që MAX e ka tashmë të siguruar në këtë rrugë (fillon me −∞);
* **β** – vlera më e mirë që MIN e ka tashmë të siguruar në këtë rrugë (fillon me +∞).

Kur **α ≥ β**, nyja ndërpritet: njëri nga lojtarët ka më lart një alternativë të paktën po aq të mirë,
prandaj loja nuk do të arrinte kurrë këtu. Rezultati në rrënjë nuk ndryshon.

Koha është O(b^d) në rastin më të keq dhe **O(b^(d/2))** kur lëvizja më e mirë shqyrtohet gjithmonë e
para. Prandaj lëvizjet **renditen**: së pari kapjet (figura më e vlefshme me figurën më të lirë) dhe
promovimet, pastaj të tjerat. Të dy algoritmet përdorin të njëjtën renditje, që krahasimi të jetë i drejtë.

**Nodes Explored** numëron çdo pozicion të vizituar, duke përfshirë rrënjën dhe gjethet.

### Shembull: Black to Move, thellësia 2

`python solve.py --side black --depth 2 --explain` (këtu janë 4 nga 28 lëvizjet, sipas radhës së shqyrtimit).
I ziu është MIN, pra kërkon vlerën më të vogël:

| Lëvizja | Përgjigjja më e mirë | Vlera e saktë | Nyje MiniMax | Nyje Alpha-Beta | β pas saj |
|---|---|---:|---:|---:|---:|
| Qxf3+ | Kxf3 | +0.60 | 5 | 5 | +0.60 |
| **Qxd4** | Qxf7+ | **+0.00** | 27 | 27 | **+0.00** |
| Kh8 | Qxd5 | +10.19 | 9 | 2 | +0.00 |
| Qe5 | dxe5 | +9.74 | 27 | 2 | +0.00 |

Pas Qxd4 i ziu ka të siguruar 0.00. Te Kh8, përgjigjja e parë e të bardhit (Qxd5) jep +10.19, pra
α = 10.19 ≥ β = 0.00. Përgjigjet e tjera s'kanë rëndësi: i bardhi ka tashmë një që e bën Kh8 më të keqe se
Qxd4. Prandaj Alpha-Beta viziton 2 nyje në vend të 9.

## 3. Evaluation Function (`evaluation.py`)

Vlera është në centipawn (100 = një ushtar) nga këndvështrimi i të bardhit. Çdo komponent është
diferenca *i bardhi − i ziu*:

| # | Komponenti | Si llogaritet |
|:-:|---|---|
| 1 | **Materiali** | ushtari 100, kali 320, oficeri 330, topi 500, mbretëresha 900 |
| 2 | **Pozicioni i figurave** | figurat: +5 për çdo hap më afër qendrës; ushtarët: +10 për çdo rresht të përparuar |
| 3 | **Siguria e mbretit** | me mbretëreshë kundërshtare: +15 për ushtar pranë mbretit, −10 për fushë të sulmuar rreth tij; pa të: +10 për çdo hap të mbretit drejt qendrës |
| 4 | **Avantazhi pozicional** | mobiliteti +2 për fushë të sulmuar nga figurat; ushtar i lirë +20·(1 + hapat); ushtar i izoluar −10 |

Komponenti 3 ndryshon sipas fazës: kur kundërshtari s'ka mbretëreshë, rreziku i matit është i vogël dhe
në endgame mbreti duhet të jetë figurë aktive.

**Vlerësimi i pozicionit të detyrës:**

| Komponenti | I bardhi | I ziu | Diferenca |
|---|---:|---:|---:|
| Materiali | 1100 | 1100 | 0 |
| Pozicioni i figurave | 30 | 25 | +5 |
| Siguria e mbretit | 5 | 10 | −5 |
| Avantazhi pozicional | 78 | 42 | +36 |
| **Gjithsej** | | | **+36** |

Avantazhi i vogël i të bardhit vjen nga ushtari i lirë në d4. Vlerësimi statik nuk e sheh se kush e ka
radhën, prandaj është i njëjtë për të dy skenarët. Dallimin e gjen kërkimi.

Peshat janë zgjedhur me dorë sipas parimeve të njohura të shahut. Materiali dominon, kurse komponentët
e tjerë zgjedhin mes pozicioneve me material të barabartë.

## 4. Rezultatet

Të gjitha tabelat janë te [results/results.md](results/results.md) dhe gjenerohen me
`python run_experiments.py`. Koha (mediana e 3 ekzekutimeve) varet nga kompjuteri, numri i nyjeve jo.

### White to Move

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move |
|:---:|:---|---:|---:|:---:|
| **1** | MiniMax | 9 | 1.5 | Qxd5 |
| **1** | Alpha-Beta | 9 | 1.4 | Qxd5 |
| **2** | MiniMax | 214 | 33.4 | Qxd5 |
| **2** | Alpha-Beta | 25 | 1.7 | Qxd5 |
| **3** | MiniMax | 4,547 | 544.5 | Qxd5 |
| **3** | Alpha-Beta | 140 | 11.8 | Qxd5 |
| **4** | MiniMax | 109,986 | 13,054.6 | Qxd5 |
| **4** | Alpha-Beta | 524 | 43.7 | Qxd5 |

### Black to Move

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move |
|:---:|:---|---:|---:|:---:|
| **1** | MiniMax | 29 | 4.6 | Qxf3+ |
| **1** | Alpha-Beta | 29 | 4.8 | Qxf3+ |
| **2** | MiniMax | 508 | 87.6 | Qxd4 |
| **2** | Alpha-Beta | 85 | 10.4 | Qxd4 |
| **3** | MiniMax | 12,720 | 1,773.8 | Qxd4 |
| **3** | Alpha-Beta | 646 | 91.4 | Qxd4 |
| **4** | MiniMax | 289,748 | 36,563.0 | Qxd4 |
| **4** | Alpha-Beta | 3,370 | 429.7 | Qxd4 |

### Evaluation Score dhe Principal Variation

Për thellësitë 1–4 janë identike te të dy algoritmet. Thellësitë 5 dhe 6 janë ekzekutuar vetëm me Alpha-Beta.

| Depth | White: Score | White: PV | Black: Score | Black: PV |
|:---:|:---:|:---|:---:|:---|
| 1 | +9.99 | 1. Qxd5 | −9.29 | 1... Qxf3+ |
| 2 | +10.01 | 1. Qxd5 f6 | +0.00 | 1... Qxd4 2. Qxf7+ |
| 3 | +10.21 | 1. Qxd5 f6 2. f4 | −2.95 | 1... Qxd4 2. Kg3 Qxf2+ |
| 4 | +10.12 | 1. Qxd5 f5 2. f4 Kh7 | −1.11 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |
| 5 | +11.30 | 1. Qxd5 f6 2. Qe6 Kh8 3. Qxf6+ | −2.96 | 1... Qxd4 2. Kh2 g5 3. Qf5 Qxf2+ |
| 6 | +10.19 | 1. Qxd5 f5 2. f4 Kh6 3. Qe6 Kh7 | −1.10 | 1... Qxd4 2. Kg3 Qf6 3. Qxf6+ Kxf6 4. f4 |

## 5. Krahasimi i performancës

![Nyjet](results/nodes.png)
![Koha](results/time.png)

| Depth | White: nyje të kursyera | White: kohë MM / AB | Black: nyje të kursyera | Black: kohë MM / AB |
|:---:|---:|---:|---:|---:|
| 1 | 0.0% | 1.1× | 0.0% | 1.0× |
| 2 | 88.3% | 19.3× | 83.3% | 8.5× |
| 3 | 96.9% | 46.2× | 94.9% | 19.4× |
| 4 | 99.5% | 298.6× | 98.8% | 85.1× |

* **Thellësia 1:** s'ka kursim, sepse çdo lëvizje e rrënjës duhet vlerësuar një herë.
* **Ndikimi i thellësisë:** me çdo ply shtesë, nyjet e MiniMax-it shumëzohen mesatarisht me ≈ 22 (Black) dhe
  ≈ 23 (White), kurse të Alpha-Beta me ≈ 5.5 dhe ≈ 4.3. Kjo është afër teorisë b^(d/2), sepse √22 ≈ 4.7.
* **Në praktikë:** për Black, Alpha-Beta në thellësinë 6 (140,899 nyje) viziton më pak nyje se MiniMax në
  thellësinë 4 (289,748).

**Ndikimi i renditjes së lëvizjeve** (Black to Move, nyje):

| Depth | MiniMax | Alpha-Beta pa renditje | Alpha-Beta me renditje |
|:---:|---:|---:|---:|
| 3 | 12,720 | 2,645 | 646 |
| 4 | 289,748 | 18,797 | 3,370 |
| 5 | – | 215,285 | 25,032 |

Alpha-Beta kursen edhe pa renditje. Me renditje kursen edhe 4–9 herë më shumë, sepse kapjet e mira
japin herët një kufi të fortë.

## 6. Analiza e lëvizjeve

**White to Move – Qxd5.** Dy mbretëreshat qëndrojnë përballë në diagonalen f3–d5. I bardhi e ka radhën dhe e
kap mbretëreshën që s'e mbron askush. Çdo lëvizje tjetër lejon Qxf3 ose Qxe4.

**Black to Move – Qxd4.** Në thellësinë 1 programi zgjedh **Qxf3+** me vlerë −9.29: mendon se fitoi një
mbretëreshë, sepse kërkimi ndalet para se të shohë Kxf3. Kjo quhet **horizon effect**. Nga thellësia 2 e sheh
rikapjen dhe kalon te **Qxd4**, që fiton një ushtar dhe e largon mbretëreshën nga sulmi. Vlera −1.10 në
thellësinë 6 i përgjigjet afërsisht epërsisë me një ushtar.

I njëjti efekt shpjegon pse vlera luhatet mes thellësive. P.sh. në thellësinë 5 linja e Black përfundon me
3... Qxf2+: programi numëron ushtarin e fituar, por nuk e sheh përgjigjen 4. Qxf2, që kap mbretëreshën. Prandaj
lëvizjet e fundit të një PV-je janë më pak të besueshme se të parat. **Lëvizja e parë mbetet e njëjtë në të
gjitha thellësitë 2–6**, prandaj përfundimi është i qëndrueshëm.

## 7. Verifikimi

`python -m unittest test_chess -v` (~35 s) kontrollon:
* **Alpha-Beta = MiniMax**: e njëjta vlerë dhe e njëjta PV në 32 pozicione, me dhe pa renditje;
* MiniMax viziton **të gjithë pemën**: numri i nyjeve përputhet me një numërim të pavarur (*perft*);
* duke luajtur PV-në arrihet te një pozicion me vlerën e raportuar;
* funksioni i vlerësimit është **simetrik**: me ngjyra të ndërruara ndryshon vetëm shenja;
* mati në një lëvizje dhe pati trajtohen saktë.

## 8. Kufizimet

* "Optimale" do të thotë optimale për thellësinë dhe funksionin e vlerësimit të dhënë, jo zgjidhje e plotë e lojës.
* Horizon effect mund të zbutet me *quiescence search* (vazhdimi i kërkimit te kapjet). Nuk është shtuar,
  sepse do ta ndryshonte numrin e nyjeve dhe krahasimin MiniMax–Alpha-Beta në thellësi fikse.
* Nuk trajtohen barazimi me përsëritje, rregulli i 50 lëvizjeve dhe materiali i pamjaftueshëm.

## 9. Përfundimi

Alpha-Beta **redukton nyjet** (deri në 99.5% në thellësinë 4), **ruan rezultatin** e MiniMax-it në çdo test dhe
**përmirëson efikasitetin**, me përfitim që rritet me thellësinë. Lëvizjet më të mira janë **Qxd5** për të
bardhin dhe **Qxd4** për të ziun.

## 10. Ekzekutimi dhe skedarët

```bash
pip install -r requirements.txt                 # chess, matplotlib (Python 3.10+)
python solve.py                                 # të dy skenarët, thellësia 3
python solve.py --side black --depth 4
python solve.py --side black --depth 2 --explain
python run_experiments.py                       # tabelat dhe grafikët (~5 min)
python -m unittest test_chess -v
```

| Skedari | Përmbajtja |
|---|---|
| `evaluation.py` | Evaluation Function me 4 komponentë |
| `search.py` | MiniMax, Alpha-Beta, renditja e lëvizjeve, matja |
| `solve.py` | analiza e një pozicioni nga linja e komandës |
| `run_experiments.py` | krahasimi → `results/` |
| `test_chess.py` | testet |
