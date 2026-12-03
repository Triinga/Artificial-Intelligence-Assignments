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
> pikën e referencës. Pasi gjetëm kodin zyrtar, kaluam te (n, n) dhe e ekzekutuam kërkimin përsëri.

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

Ekzekutuar në **Kaggle** (4 CPU): **4 algoritme × 3 instanca × 2 seed = 24 ekzekutime**, **600 s** secili,
4 paralelisht, rreth 61 min gjithsej. Kodi në Kaggle është identik me atë në repository, dhe testet
kaluan edhe atje. Të gjithë algoritmet nisin nga e njëjta zgjidhje konstruktive dhe kanë të njëjtën
kohë. Tabelat e plota janë te [results/results.md](results/results.md), kurse të dhënat e papërpunuara
te `results/summary.json`.

**Fronti final** (bashkimi i të gjitha ekzekutimeve, 20 pikat me HV maksimal), me **score-in zyrtar**
= −HV me pikë reference (n, n), sa më negativ aq më mirë:

| Instanca | Konstruktive më e mirë | **Fronti final** | Kufiri teorik (−n²) | HV / n²: konstruktive → final |
|---|---|---|---|---|
| easy (small-graph) | −1 814 518 (min-degree) | **−1 821 865** | −1 841 449 | 0.9854 → **0.9894** |
| medium (medium-graph) | −1 605 253 (min-fill) | **−1 694 248** | −1 957 201 | 0.8202 → **0.8656** |
| hard (large-graph) | −4 793 652 (min-degree) | **−5 408 877** | −5 885 476 | 0.8145 → **0.9190** |

Për krahasim, **top score-i në renditjen zyrtare për small-graph është −1 829 919**. Rezultati ynë
(−1 821 865) është 99.6% e tij.

**Krahasimi i algoritmeve:** score zyrtar (−HV) i 20 pikave më të mira të çdo ekzekutimi, sa më
negativ aq më mirë; numrat janë seed 1 / seed 2. Më i miri për çdo instancë është me të theksuar.

| Algoritmi | easy | medium | hard | Vlerësime / ekzekutim (easy / medium / hard) |
|---|---|---|---|---|
| Konstruktive (fillimi) | −1 814 518 | −1 605 253 | −4 793 652 | – |
| Hill Climbing | −1 814 595 / −1 814 598 | −1 628 394 / −1 624 805 | **−5 405 520** / −5 401 295 | ≈ 186 000 / 164 000 / 72 000 |
| Simulated Annealing | −1 821 184 / −1 821 188 | −1 687 765 / −1 686 433 | −4 793 765 / −4 800 220 | ≈ 187 000 / 163 000 / 81 000 |
| Iterated Local Search | **−1 821 433** / −1 816 530 | −1 676 055 / **−1 689 103** | −5 403 558 / −5 401 118 | ≈ 185 000 / 165 000 / 72 000 |
| Algoritëm evolutiv (GA) | −1 814 557 / −1 814 547 | −1 609 555 / −1 608 758 | −4 909 623 / −4 871 932 | ≈ 91 000 / 38 000 / 3 000 |

Pikat e frontit final, si (madhësia e torsos, gjerësia):
* **easy:** (1357, 20), (879, 19), (815, 18), … , (130, 2), (80, 1)
* **medium:** (1399, 270), (976, 260), (873, 253), … , (124, 32), (60, 16)
* **hard:** (2426, 499), (2376, 449), (2326, 399), … , (1540, 187), (1411, 173), … , (192, 63), (91, 28)

![Konvergjenca](results/convergence.png)

![Frontet Pareto](results/pareto_fronts.png)

**Analiza:**
* **Metaheuristikat e përmirësojnë shumë frontin konstruktiv**, sidomos në grafet e dendura. Te hard,
  min-degree jep gjerësi ≈ 500 për çdo torso të madhe. Pas kërkimit, torsoja me 1 540 nyje ka gjerësi
  187 dhe ajo me 2 376 nyje ka gjerësi 449. Score-i zyrtar përmirësohet nga −4 793 652 në −5 408 877
  (+13%). Te medium përmirësimi është +5.5%, kurse te easy vetëm +0.4%, sepse min-degree jep tashmë
  HV / n² = 0.985.
* **Nuk ka një algoritëm më të mirë për çdo instancë.** Te easy dhe medium fitojnë **SA dhe ILS**:
  pranimi i përkeqësimeve (SA) ose perturbimi (ILS) i nxjerr nga optimumi lokal ku ngec hill climbing
  (te medium HC arrin vetëm 1.63 milion, SA dhe ILS ≈ 1.69 milion). Te hard fitojnë **HC dhe ILS**.
* **SA dështon te hard.** Temperatura fillestare kalibrohet nga mesatarja e përkeqësimeve të rastit.
  Te grafi hard ato janë shumë të mëdha, prandaj ka shumë gjasa që T₀ të dalë shumë e lartë: SA pranon
  pothuajse çdo përkeqësim dhe nuk përmirësohet (4.80 milion, sa konstruktivja). HC dhe ILS, që nuk pranojnë përkeqësime, arrijnë 5.40
  milion. Pra rezultati i SA-së varet shumë nga kalibrimi i temperaturës.
* **Hill climbing** është i mjaftueshëm kur peizazhi ka shumë rrafshina që kalohen me lëvizje anësore
  (hard). Ngec kur duhen lëvizje përkeqësuese për të dalë nga optimumi lokal (medium, easy).
* **Algoritmi evolutiv (GA) është më i dobëti.** Arsyeja kryesore është kostoja: çdo fëmijë është
  renditje e re, prandaj vlerësuesi ndërtohet nga fillimi (≈ 85 ms për hard). Lëvizjet e kërkimit lokal
  përditësohen në mënyrë inkrementale (≈ 3 ms). Kështu GA bën vetëm ≈ 3 000 vlerësime te hard, kundrejt
  ≈ 72 000 të ILS-së. Përveç kësaj, kryqëzimi OX e prish strukturën lokale të renditjes së eliminimit,
  e cila është e rëndësishme për gjerësinë. Megjithatë GA e përmirëson konstruktiven (te hard
  4.79 → 4.91 milion).
* **Kurbat e konvergjencës** kanë rrafshina të gjata e pastaj ngjitje të shpejta. Shumica e lëvizjeve
  nuk e ndryshojnë gjerësinë maksimale. Pasi zhvendoset nyja "bottleneck", gjerësia bie për shumë prage
  njëherësh. Kjo e arsyeton zgjedhjen e lëvizjeve mbi **nyjet kritike** dhe lëvizjet anësore.
* **Bashkimi i ekzekutimeve ndihmon:** fronti final është më i mirë se çdo ekzekutim i veçantë (hard:
  5 408 877 kundrejt max 5 405 520), sepse ekzekutime të ndryshme gjejnë pika të mira në rajone të
  ndryshme të frontit.
* Me vetëm 2 seed për algoritëm, dallimet e vogla (p.sh. SA kundrejt ILS te easy) nuk janë
  statistikisht të sigurta. Dallimet e mëdha (SA te hard, GA kudo) janë të qëndrueshme në të dy seed-et.

**Skedarët e dorëzimit** (`submissions/*.json`) janë në formatin zyrtar të ESA-s: 20 vektorë për
instancë, secili me n + 1 numra të plotë, me `problem` = `small-graph` / `medium-graph` / `large-graph`.
Pas shkarkimit nga Kaggle u **rivlerësuan lokalisht** me `python official_score.py`, dhe japin saktësisht
të njëjtin score.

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
