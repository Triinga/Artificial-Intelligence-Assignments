# Problemi 4 – Torso Decompositions (ESA SpOC-3) me Metaheuristika

**Kërkesa e detyrës:** të zgjidhet problemi
[Torso Decompositions](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About) duke përdorur
algoritme metaheuristike. Sipas rekomandimit të profesorit, ekzekutimi bëhet në **Kaggle** (CPU falas):
[kaggle.com/code/tringab/torso-decompositions-spoc3](https://www.kaggle.com/code/tringab/torso-decompositions-spoc3).

## 1. Problemi (sipas README-s zyrtare)

Burimi: [github.com/esa/SpOC3 – Challenge 1](https://github.com/esa/SpOC3/tree/main/Challenge%201%20Torso%20Decompositions).
Faqja e platformës ngarkohet me JavaScript, prandaj u përdor README-ja zyrtare në GitHub, ku janë
përkufizimet dhe instancat.

* **Hyrja:** graf i padrejtuar dhe i lidhur G me nyje 0..n−1 (listë brinjësh).
* **Vektori i vendimit:** `x = [p₁, …, pₙ, t]`, ku p është permutacion i nyjeve dhe t ∈ {0, …, n−1}.
* **Orientimi:** brinja {u, v} orientohet (u, v) nëse u del para v në permutacion.
* **Brinjët e reja:** skanohet permutacioni nga e majta në të djathtë. Kur nyja u ka dy brinjë dalëse
  drejt v dhe w që nuk janë fqinjë, shtohet brinja {v, w}.
* **Torso:** n − t nyjet e fundit. **Madhësia** = n − t. **Gjerësia** = outdegree maksimal i një nyjeje të
  torsos, duke numëruar edhe brinjët e reja.
* **Objektivat:** madhësia e torsos **maksimale** (t minimal) dhe gjerësia **minimale**. Problemi është
  shumë-objektiv: dorëzohen **≤ 20 vektorë** dhe cilësia matet me **hypervolume**. Nëse ndonjë nyje e
  permutacionit (edhe para pragut t) ka grad mbi 500, gjerësia vlerësohet si 501.

| Instanca | ID e problemit | Nyje | Brinjë |
|---|---|---|---|
| easy | `small-graph` | 1 357 | 2 280 |
| medium | `medium-graph` | 1 399 | 13 799 |
| hard | `large-graph` | 2 426 | 253 895 |

## 2. Funksioni i vlerësimit dhe validimi

Kodi zyrtar i vlerësimit (UDP i pygmo-s) **nuk është publik**: nuk ndodhet as në GitHub, as në serverin
e të dhënave. Prandaj u implementua sipas përkufizimit zyrtar (`torso.py`) dhe u validua:

1. **Shembulli zyrtar:** për grafin me 10 nyje dhe `x = [0,1,2,4,5,3,6,8,9,7,6]` jep **madhësi 4, gjerësi 2**,
   saktësisht si README-ja.
2. **Procedura fjalë për fjalë:** në 200 grafe të rastësishme, outdegree-t përputhen me një simulim të
   drejtpërdrejtë të procedurës zyrtare (`test_torso.py`).

**Efikasiteti.** Procedura e shtimit të brinjëve është "loja e eliminimit". Kur përpunohet nyja në
pozicionin i, fqinjët e saj të mëvonshëm bëhen klikë. Mjafton t'ia kalojmë bashkësinë e tyre fqinjit
më të hershëm, sepse klika përhapet kur të përpunohet ai (Rose, Tarjan & Lueker, 1976). Bashkësitë
ruhen si **bitset-e** (Python int), prandaj një vlerësim kushton O(n) operacione: rreth 2–4 ms edhe për
grafin hard. Lëvizjet swap/insert i përditësojnë bitset-et në mënyrë **inkrementale**.

**Një permutacion jep një front të tërë.** Për çdo prag t, gjerësia është `w(t) = max_{i ≥ t} outdeg(i)`
(maksimumi i sufiksit). Kështu çdo permutacion jep menjëherë pikat (t, w(t)) për të gjitha t.

**Score-i zyrtar.** Në faqen e problemit në platformën e ESA-s (optimize.esa.int → SpOC 3 → *Evaluation
code*) gjendet kodi zyrtar i vlerësimit (`graph_torso_udp`, klasë UDP e pygmo-s). Prej tij del:

* `fitness(x) = [gjerësia, t]`, ku të dyja minimizohen;
* nëse **ndonjë** nyje e permutacionit ka grad > 500 (edhe para pragut t), gjerësia = 501;
* **score = −HV** me pikë reference **(n, n)** (funksioni `combine_scores`): sa më negativ, aq më mirë.

Prandaj score-i del "minus miliona": kufiri teorik është −n², pra −1 841 449 (easy), −1 957 201 (medium)
dhe −5 885 476 (hard). `torso.py` e ndjek këtë formulë saktësisht (funksioni `torso.score`), dhe
`python official_score.py` llogarit score-in zyrtar të skedarëve të dorëzimit. Raportojmë edhe HV / n².

> Në versionin e parë HV llogaritej me pikë reference (n, 501), sepse README-ja në GitHub nuk e jep
> pikën e referencës. Pasi gjetëm kodin zyrtar, kaluam te (n, n). Tabelat e ekzekutimeve në Kaggle
> (§4) janë ende me (n, 501); dallimi është konstant për çdo instancë, pra krahasimi mes algoritmeve
> nuk ndryshon.

## 3. Algoritmet

### 3.1 Zgjidhjet fillestare (konstruktive)
* **Min-degree:** eliminohet gjithmonë nyja me shkallën më të vogël në grafin aktual (me brinjët e shtuara).
* **Min-fill:** eliminohet nyja që shton më pak brinjë të reja. Përdoret vetëm për easy dhe medium, sepse
  për hard është shumë e shtrenjtë.

Këto janë heuristikat klasike për renditjen e eliminimit (treewidth). Gjerësia e permutacionit të plotë
(t = 0) është pikërisht gjerësia e eliminimit.

### 3.2 Funksioni objektiv për metaheuristikat
Maksimizohet hypervolume-i i frontit të plotë që jep permutacioni:

$$HV(\pi) = \sum_{t=0}^{n-1} \big(n - w_\pi(t)\big)$$

Kështu problemi shumë-objektiv kthehet në një objektiv të vetëm, pa humbur informatë për asnjë prag t.
Të gjitha pikat jo-dominuese që gjenden gjatë kërkimit ruhen në një **arkiv**.

### 3.3 Lëvizjet (fqinjësia)
* **swap(i, j)**: ndërron dy nyje;
* **insert(i, j)**: e zhvendos një nyje nga pozicioni i në j.

Arsyetimi për zgjedhjen e pozicioneve:
* 50%: j zgjidhet **afër** i-së (|i − j| ≤ 30). Ndryshimet e vogla në renditjen e eliminimit e ruajnë
  strukturën e mirë që gjeti heuristika konstruktive.
* 30%: i është një **nyje kritike**, d.m.th. ajo që e përcakton gjerësinë për një prag (deg(i) = w(i)).
  Kështu sulmohet drejtpërdrejt "bottleneck"-u.
* 20%: dy pozicione krejt të rastit, për diversifikim.

Në provat e para, lëvizjet krejt të rastit pothuajse gjithmonë e përkeqësonin zgjidhjen min-degree, dhe
kjo e motivoi fqinjësinë lokale.

Të katër metaheuristikat (§3.4–3.7) përdorin të njëjtin objektiv dhe të njëjtat lëvizje, prandaj
krahasohen drejtpërdrejt. Renditja shkon nga më e thjeshta te më e avancuara: **hill climbing → SA →
ILS → algoritëm evolutiv**.

### 3.4 Hill Climbing (HC)
* Një zgjidhje e vetme, që fillon nga renditja konstruktive.
* Në çdo hap provohet një lëvizje e rastit (swap/insert). Pranohet vetëm nëse objektivi **rritet ose
  mbetet i njëjtë** (lëvizja anësore lejon kalimin nëpër plateau). Përndryshe lëvizja anulohet.
* Nuk pranon kurrë përkeqësime dhe nuk ka perturbim, prandaj ngec në optimumin e parë lokal. Shërben si
  bazë krahasimi për metaheuristikat e tjera.

### 3.5 Simulated Annealing (SA)
* Përkeqësimi Δ < 0 pranohet me probabilitet exp(Δ/T).
* **T₀ kalibrohet automatikisht** si mesatarja e |Δ| e 100 lëvizjeve përkeqësuese. Kështu në fillim një
  përkeqësim tipik pranohet me probabilitet ≈ e⁻¹.
* T ulet **gjeometrikisht** sipas kohës, nga T₀ deri në 0.01.

### 3.6 Iterated Local Search (ILS)
* **Kërkim lokal:** hill climbing me first improvement mbi lëvizje të rastit, duke lejuar lëvizje anësore
  (plateau), deri në 200 dështime radhazi.
* **Perturbim:** 8 lëvizje të rastit.
* **Pranimi:** vazhdohet nga zgjidhja e re nëse nuk është më e keqe se më e mira; përndryshe kthehet te
  më e mira.

### 3.7 Algoritëm evolutiv (gjenetik, GA)
* **Individi** = një renditje e nyjeve; **fitness** = hypervolume i frontit të saj.
* **Popullata** (20 individë): zgjidhja konstruktive + 19 kopje të saj me nga 30 lëvizje të rastit.
* **Seleksioni:** turne me 3 individë (fiton më i miri).
* **Kryqëzimi:** *Order Crossover (OX)*. Fëmija merr një segment nga prindi 1 në të njëjtat pozicione,
  kurse pozicionet e tjera mbushen me nyjet e mbetura sipas rendit të prindit 2. Kështu fëmija është
  gjithmonë permutacion i vlefshëm dhe trashëgon rendin relativ të nyjeve nga të dy prindërit.
* **Mutacioni:** 1–3 lëvizje swap/insert me probabilitet 0.9.
* **Elitizmi:** 2 individët më të mirë kalojnë drejtpërdrejt në gjeneratën tjetër, prandaj më i miri
  nuk humbet kurrë.

### 3.8 Fronti final
Bashkohen arkivat e të gjitha ekzekutimeve dhe frontet konstruktive. Me **programim dinamik** zgjidhen
≤ 20 pikat që **maksimizojnë hypervolume-in**; në 2D kjo zgjedhje është optimale dhe testohet kundrejt
forcës brutale. Çdo vektor i zgjedhur **rivlerësohet** me `torso.evaluate` para se të shkruhet në skedarin
e dorëzimit.

## 4. Rezultatet

> Rezultatet më poshtë janë nga ekzekutimi i parë në Kaggle (vetëm SA dhe ILS, 900 s). Ekzekutimi i ri
> me të katër algoritmet (HC, SA, ILS, GA, 600 s, score zyrtar) do ta zëvendësojë këtë seksion.

Ekzekutuar në **Kaggle** (4 CPU, Python 3.13): **900 s për ekzekutim**, **2 seed** për çdo algoritëm,
12 ekzekutime paralelisht, 46 min gjithsej. Testet kaluan edhe në Kaggle. Tabelat e plota janë te
[results/results.md](results/results.md) dhe të dhënat e papërpunuara te `results/summary.json`.

**Fronti final** (≤ 20 pika), me **score-in zyrtar** = −HV me pikë reference (n, n):

| Instanca | Konstruktive më e mirë | **SA + ILS (fronti final)** | Kufiri teorik (−n²) | HV / n²: konstruktive → final |
|---|---|---|---|---|
| easy (small-graph) | −1 814 518 (min-degree) | **−1 822 787** | −1 841 449 | 0.9854 → **0.9899** |
| medium (medium-graph) | −1 605 253 (min-fill) | **−1 703 825** | −1 957 201 | 0.8202 → **0.8705** |
| hard (large-graph) | −4 793 652 (min-degree) | **−5 435 470** | −5 885 476 | 0.8145 → **0.9235** |

Për krahasim, **top score-i në renditjen zyrtare për small-graph është −1 829 919**. Rezultati ynë
(−1 822 787) është 99.6% e tij.

Pas gjetjes së kodit zyrtar, 20 pikat u **rizgjodhën** nga të gjitha pragjet t të permutacioneve të
dorëzuara (`python official_score.py --reselect`). Te hard kjo e përmirësoi score-in nga −5 341 022 në
−5 435 470: një vektor kishte grad > 500 para pragut (pra gjerësi 501 sipas kodit zyrtar), dhe u shtua
pika me t = 0 (torso = grafi i tërë, gjerësi 499), e cila me pikë reference (n, n) ka vlerë të madhe.

**Për çdo ekzekutim** (staircase HV = funksioni objektiv; HV20 = HV i 20 pikave më të mira të atij ekzekutimi):

| Instanca | Algoritmi | Seed 1: staircase HV / HV20 | Seed 2: staircase HV / HV20 | Vlerësime / ekzekutim |
|---|---|---|---|---|
| easy | SA | 660 648 / 660 982 | 659 432 / 659 435 | ≈ 244 000 |
| easy | ILS | 660 040 / 660 404 | 652 954 / 654 938 | ≈ 241 000 |
| medium | SA | 350 758 / 407 275 | 424 996 / 440 713 | ≈ 216 000 |
| medium | ILS | 423 083 / 423 413 | **442 927** / 439 055 | ≈ 218 000 |
| hard | SA | 773 624 / 755 989 | 663 501 / 648 590 | ≈ 97 000 |
| hard | ILS | **781 455** / 763 201 | 774 736 / 758 439 | ≈ 97 000 |

Pikat e frontit final, si (madhësia e torsos, gjerësia):
* **easy:** (1357, 20), (972, 19), (898, 18), (784, 17), (782, 16), (567, 15), … , (160, 2), (84, 1)
* **medium:** (1399, 270), (995, 260), (866, 250), … , (111, 26), (70, 15)
* **hard:** (2426, 499), (2376, 449), (2326, 399), … , (195, 52), (99, 27)

![Konvergjenca](results/convergence.png)

![Frontet Pareto](results/pareto_fronts.png)

**Analiza:**
* **Metaheuristikat e përmirësojnë shumë frontin konstruktiv**, sidomos në grafet e dendura. Te hard,
  min-degree jep gjerësi ≈ 500 për çdo torso me mbi 500 nyje. Pas kërkimit, një torso me 1 554 nyje ka
  gjerësi 173, dhe ajo me 2 376 nyje ka gjerësi 449. Score-i zyrtar përmirësohet nga −4 793 652 në
  −5 435 470 (+13%).
* **Te easy** fitimi është i vogël (+0.5%), sepse min-degree është tashmë shumë i mirë: gjerësia e plotë
  është 20, dhe HV / n² është 0.985 që në fillim. Megjithatë fronti fiton pika të reja për torso të mesme
  (p.sh. madhësi 567 me gjerësi 15 në vend të 20).
* **Te hard ILS është më i qëndrueshëm se SA:** dy seed-et e ILS japin 781 455 dhe 774 736, kurse SA jep
  773 624 dhe 663 501. Kjo nuk vlen për çdo instancë: te easy ILS me seed 2 pothuajse nuk e
  përmirësoi zgjidhjen (652 927 → 652 954), kurse SA po. Me vetëm 2 seed, dallimi mes algoritmeve
  nuk është statistikisht i sigurt. Te medium SA me seed 1 nuk e përmirësoi objektivin brenda 900 s: kurba është e
  sheshtë. Megjithatë arkivi i tij gjeti pika të dobishme (HV20 = 407 275 > 348 951).
* **Kurbat e konvergjencës** kanë rrafshina të gjata e pastaj ngjitje të shpejta. Shumica e lëvizjeve
  nuk e ndryshojnë gjerësinë maksimale (peizazh me plateau). Pasi zhvendoset nyja "bottleneck", gjerësia
  bie për shumë prage njëherësh. Kjo e arsyeton zgjedhjen e lëvizjeve mbi **nyjet kritike** dhe
  pranimin e lëvizjeve anësore te ILS.
* Te easy dhe hard kurbat ende rriten në fund të 900 s, prandaj me më shumë kohë fronti do të
  përmirësohej edhe më.
* **Bashkimi i ekzekutimeve ndihmon:** te hard fronti final është më i mirë se çdo ekzekutim i veçantë
  (në metrikën e Kaggle-it: HV 767 112 kundrejt max 763 201), sepse ekzekutimet e ndryshme gjejnë pika të mira në rajone të
  ndryshme të frontit.

**Skedarët e dorëzimit** (`submissions/*.json`) janë në formatin zyrtar të ESA-s: 20 vektorë për
instancë, secili me n + 1 numra të plotë, me `problem` = `small-graph` / `medium-graph` / `large-graph`.
Pas shkarkimit nga Kaggle u **rivlerësuan lokalisht** dhe japin saktësisht të njëjtin HV.

## 5. Ekzekutimi

**Në Kaggle** (versioni i raportuar):
* notebook-u `kaggle/torso_decompositions.ipynb` ndërtohet me `python make_notebook.py --seconds 600 --seeds 2`;
* dërgohet me `kaggle kernels push -p kaggle`;
* rezultatet merren me `kaggle kernels output tringab/torso-decompositions-spoc3`.

**Lokalisht:**

```bash
pip install -r ../requirements.txt
python -m unittest test_torso -v              # validimi i vlerësimit
python official_score.py                      # score-i zyrtar (−HV, ref (n, n)) i submissions/*.json
python run.py --report-only                   # rindërton results.md nga summary.json
python run.py --seconds 30                    # provë e shkurtër (të gjitha instancat, paralel)
python run.py --seconds 600 --seeds 2         # si në Kaggle
```

## 6. Skedarët

| Skedari | Përmbajtja |
|---|---|
| `torso.py` | leximi i grafit, vlerësimi, fronti, hypervolume, zgjedhja e 20 pikave (DP) |
| `search.py` | vlerësuesi inkremental, min-degree, min-fill, HC, SA, ILS, GA (me Order Crossover) |
| `official_score.py` | score-i zyrtar i dorëzimeve (−HV, pikë reference (n, n)) dhe rizgjedhja e 20 pikave |
| `run.py` | ekzekutimi paralel, bashkimi i fronteve, dorëzimet, tabela dhe grafikët |
| `make_notebook.py` | ndërton notebook-un e Kaggle nga këta skedarë |
| `kaggle/` | notebook-u dhe metadata e Kaggle |
| `test_torso.py` | testet e vlerësimit (shembulli zyrtar, procedura fjalë për fjalë, hypervolume) |
| `data/` | instancat zyrtare (easy, medium, hard) |
| `results/` | tabela, grafikët dhe `summary.json` nga Kaggle |
| `submissions/` | skedarët JSON në formatin zyrtar të dorëzimit (≤ 20 vektorë për instancë) |
