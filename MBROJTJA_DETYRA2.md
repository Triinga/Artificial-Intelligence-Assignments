# Mbrojtja: Detyra 2 (Inteligjenca Artificiale)

> **Si ta përdorësh:** lexoje pjesën 1–3 dy herë. Te pjesa 5 (pyetjet), mbulo përgjigjen me dorë, përgjigju me zë, pastaj kontrollo.

---

## 1. Historia në 1 minutë

Kemi **4 probleme shumë të vështira**: kanë aq shumë mundësi sa s'mund t'i provosh të gjitha.
Detyra mëson **4 mënyra si AI i zgjidh pa i provuar të gjitha**:

| # | Problemi | Teknika | Me një fjali |
|---|---|---|---|
| 1 | Blocked N-Queens | **A\*** | kërko me një hamendje (heuristikë) që zbulon herët rrugët pa dalje |
| 2 | 100 mysafirë, 10 tavolina | **SAT** | përkthe problemin në rregulla po/jo, dhe solver-i e zgjidh |
| 3 | Killer Sudoku | **CSP** | provo shifra, por fshi menjëherë ato që s'mund të shkojnë |
| 4 | Torso (gara e ESA-s) | **Local search** | merr një zgjidhje dhe përmirësoje pak nga pak |

**1, 2, 3** pyesin: "**a ka zgjidhje?**" (kërkim i plotë, mund të vërtetojë që s'ka).
**4** pyet: "**sa e mirë mund të jetë?**" (optimizim, s'garanton më të mirën).

**Ideja që i lidh të gjitha:** zbulo dhe preji **sa më herët** rrugët pa dalje, duke përdorur **njohurinë për problemin**.

---

## 2. Katër kartela (çdo kartelë: problemi → teknika → si → pse → rezultati)

### 🟦 Kartela 1: Mbretëreshat (A\*)

| | |
|---|---|
| **Problemi** | Tabelë N×N me disa katrorë të bllokuar. Vendos N mbretëresha pa u sulmuar (rresht, kolonë, diagonale). |
| **Kërkesa** | A\* + 3 heuristika + propozo një heuristikë admissible. |
| **Teknika** | **A\*** zgjedh nyjen me **f = g + h** më të vogël. g = e kaluara (sa kam paguar), h = hamendja (sa më ka mbetur). |
| **Si** | Mbretëreshat vendosen rresht pas rreshti. 4 heuristika: <br>**h1** = sa mbretëresha kanë mbetur <br>**h2** = h1, ose ∞ nëse ndonjë rresht s'ka asnjë vend <br>**h3** = h1 + penalizim → **JO admissible** <br>**h4 (e jona)** = zinxhiri i rreshtave me një vend + kontrolli i kolonave të ndryshme (matching) |
| **Pse** | Çdo zgjidhje kushton njësoj (N), prandaj heuristika ndihmon **vetëm** duke **zbuluar herët rrugët pa dalje**. h4 e bën këtë më mirë. |
| **Rezultati** | h4: **15/16** tabela, ~240 mijë hapa. h1: 11/16, ~553 mijë. |
| 🧠 **Mbaje mend** | **"16 tabela, 2 matje"** (sa zgjidhi + sa hapa) · h3 thotë **5.25** kur duhen **4** |

### 🟩 Kartela 2: Mysafirët (SAT)

| | |
|---|---|
| **Problemi** | 100 mysafirë, 10 tavolina × 10. Armiqtë ndaras, çiftet bashkë, 4–6 burra për tavolinë. |
| **Kërkesa** | Të definohet **formula SAT**. |
| **Teknika** | **SAT** = rregulla po/jo (klauzola) në formën **CNF**, të cilat ia japim një **SAT solver-i** të gatshëm (CaDiCaL). |
| **Si** | Variablat **x(i,t)** = "a ulet mysafiri i në tavolinën t?", **1000** variabla. Çdo kusht bëhet klauzolë. Numërimi (≤ 10) me **sequential counter**. |
| **Pse** | Tavolinat janë **identike**, prandaj çdo zgjidhje ka miliona kopje. Shtuam **thyerjen e simetrisë**: tavolinat numërohen me radhë, mbetet një kopje. |
| **Rezultati** | "11 armiq në 10 tavolina": nga **TIMEOUT → menjëherë**. |
| 🧠 **Mbaje mend** | **"DHE e OSE-ve"** (CNF) · **"Formula hyn, plani del"** · **"Vendim → Propagim → Kthehu"** |

### 🟨 Kartela 3: Killer Sudoku (CSP)

| | |
|---|---|
| **Problemi** | Sudoku + kafaze me shumë. Te niveli expert s'ka asnjë shifër të dhënë. |
| **Kërkesa** | Të zgjidhet me **CSP / Constraint Programming**. |
| **Teknika** | **CSP** = variabla (81 katrorë) + domene (1–9) + rregulla (pa përsëritje, shumat). Zgjidhet me **backtracking**. |
| **Si** | **Forward checking**: fshi shifrën nga fqinjët, dhe nëse dikush mbetet bosh, kthehu menjëherë. **MRV**: fillo me katrorin me më pak mundësi. **Kombinimet e kafazeve**: p.sh. 2 katrorë me shumë 3 → vetëm {1, 2}. |
| **Pse** | Pa kombinime, shuma kontrollohet vetëm në fund, që është vonë. Me kombinime, shumat fshijnë shifrat **që në fillim**. |
| **Rezultati** | Expert: **2.5 milion → 307** hapa. CP-SAT vërtetoi që zgjidhja është **unike**. |
| 🧠 **Mbaje mend** | **"Fshi herët"** · kafazi **3 → {1, 2}** |

### 🟥 Kartela 4: Torso (Local search)

| | |
|---|---|
| **Problemi** | Jepet një graf. Gjej **renditjen e nyjeve**: çdo nyje i lidh mes vete fqinjët që vijnë pas saj. Torso = nyjet pas pragut t. |
| **Input / Output** | **Input:** grafi (easy, medium, hard). **Output (decision vector):** **renditja + t**, deri në **20** të tilla. 🧠 *radha e njerëzve + vija* |
| **Objektivat** | torso **e madhe** + gjerësi **e vogël**, që kundërshtojnë njëri-tjetrin → kompromise → **fronti Pareto**, i matur me **hypervolume**. |
| **Teknika** | **Local search**: fillo me **min-degree**, pastaj ndrysho pak (swap/insert). **HC**, **SA**, **ILS**, **GA**. |
| **Pse** | Renditjet janë **n!** (mbi 7 000 shifra). S'mund të provohen. Kërkojmë **më të mirën brenda kohës**. |
| **Rezultati** | Easy: **99.6%** e më të mirit në garë. Hard: **+13%**. GA më i dobëti. SA dështoi te hard. |
| 🧠 **Mbaje mend** | **"Renditje, dy qëllime, graf i madh"** · **"499 → 500 → rënie → temperaturë e lartë → pranon gjithçka"** |

---

## 3. Truket për mbajtje mend (lexoji 3 herë)

| Truku | Përgjigjet pyetjes |
|---|---|
| **f = g + h**: e kaluara + hamendja | Çka është A\*? |
| **"S'e mbivlerëson kurrë"** (GPS: *të paktën* 80 km) | Çka është admissible? |
| **"16 tabela, 2 matje"** | Si e zgjodhët heuristikën më të mirë? |
| **"DHE e OSE-ve"** | Çka është CNF? |
| **"Formula hyn, plani del"** (ose UNSAT) | Çka del si output te SAT? |
| **"Vendim → Propagim → Kthehu"** | Si vendos solver-i ku ulet mysafiri? |
| **"Unit = mundësia e vetme që ka mbetur"** | Çka është unit propagation? |
| **"Tavolinat identike → kopje → i numërojmë me radhë → mbetet një"** | Pse thyerja e simetrisë? |
| **"PO/JO, GJIGANTE, KOHË"** | Pse jo gjithçka me SAT? |
| **"SAT = CSP me vetëm po/jo"** | SAT kundrejt CSP? |
| **"Fshi herët"** | Forward checking / kombinimet |
| **"Renditje, dy qëllime, graf i madh"** | Vështirësia te Torso? |
| **"Radha + vija"** | Input/output, decision vector |
| **"Laptopi: i lirë apo i fuqishëm"** | Fronti Pareto |
| **"Sipërfaqja, sa më e madhe aq më mirë"** | Hypervolume |
| **"499 → 500 → rënie → temperaturë e lartë → pranon gjithçka"** | Pse dështoi SA? |
| **"HC → goditje → HC"** | ILS |
| **"48, SA, 2"** | Kufizimet |
| **"Kontroll i pavarur nga algoritmi"** | Si e dini që zgjidhja është e saktë? |

---

## 4. Harta e kodit

**Ctrl+F → `def` + emri i funksionit**

| Çka | Skedari | Kërko |
|---|---|---|
| A\*, h1–h4, matching | `01_blocked_nqueens_astar/astar.py` | `def astar`, `def h4`, `def has_perfect_matching` |
| Formula SAT, simetria, counter | `02_sat_wedding_seating/encoding.py` | `def _build`, `if self.symmetry`, `def at_most_seqcounter` |
| Thirrja e solver-it | `02_sat_wedding_seating/sat_runner.py` | `Solver(` |
| Kontrolli i planit | `02_sat_wedding_seating/encoding.py` | `def verify_plan` |
| Kombinimet, FC, MRV | `03_killer_sudoku_csp/csp_solver.py` | `def _combos`, `def _assign`, `def _search` |
| CP-SAT | `03_killer_sudoku_csp/cpsat_solver.py` | `def build_model` |
| Torso: vlerësimi, 501, Pareto, HV | `04_.../torso.py` | `def evaluate`, `WIDTH_CAP`, `def pareto_filter`, `def hypervolume` |
| Torso: algoritmet | `04_.../search.py` | `def hill_climbing`, `def simulated_annealing`, `def iterated_local_search`, `def genetic_algorithm`, `class Archive` |

🧠 **`torso.py` = si vlerësohet · `search.py` = algoritmet**

**Rreshtat kyç:**
- A\*: `g + 1 + hc` → kjo është **f = g + h**. Nëse `hc == INF`, nyja s'shtohet (krasitje).
- HC: `if val >= cur:` → pranon vetëm nëse s'bëhet më keq.
- SA: `if d >= 0 or rng.random() < math.exp(d / T):` → **ai "or" është i gjithë dallimi nga HC**.
- 501: `if max(deg) >= WIDTH_CAP: return [WIDTH_CAP] * n`
- `assert kusht, "mesazh"` → **kontroll**: nëse kushti s'vlen, programi ndalet me atë mesazh. Te `evaluate`: kontrollon që renditja ka çdo nyje një herë dhe që t është brenda kufijve.
- `pareto_filter` → mban vetëm pikat që **s'i dominon askush**: për çdo gjerësi, torso më e madhe, dhe vetëm pikat me gjerësi më të vogël se të gjitha para tyre.

---

## 5. Pyetje–Përgjigje (mbulo përgjigjen, thuaje me zë)

### A\* dhe heuristikat

**P: Çka është heuristika?**
➜ Një **vlerësim (hamendje) sa larg jam nga qëllimi**. I ndihmon algoritmit të zgjedhë rrugët më premtuese.

**P: Çka është A\*?**
➜ Algoritëm kërkimi që zgjedh gjithmonë nyjen me **f = g + h** më të vogël: g = sa kam paguar, h = sa vlerësoj që ka mbetur. Me heuristikë admissible, gjen zgjidhjen më të mirë.

**P: Çka është admissible / jo-admissible?**
➜ **Admissible** = s'e mbivlerëson kurrë koston e vërtetë (optimiste). **Jo-admissible** = ndonjëherë thotë më shumë se e vërteta. Te ne h1, h2, h4 janë admissible, h3 jo.

**P: Cilat heuristika i përdorët?**
➜ h1 = sa mbretëresha kanë mbetur; h2 = h1 ose ∞ nëse ndonjë rresht s'ka vend; h3 = h1 + penalizim; h4 = jona: rreshtat me një vend + kontrolli i kolonave.

**P: Pse h3 s'është admissible?**
➜ Shton penalizim mbi numrin e mbretëreshave që kanë mbetur, pra **mbivlerëson**. Në tabelën 4×4 thotë **5.25**, por duhen **4**. Rezultati: zgjidhi vetëm 8/16.

**P: Pse h4 është admissible?**
➜ Jep ose numrin e mbretëreshave që kanë mbetur (kostoja e vërtetë), ose ∞ **vetëm kur vërtet s'ka zgjidhje**: rreshti me një vend e ka patjetër mbretëreshën aty, dhe çdo zgjidhje i ka mbretëreshat në kolona të ndryshme.

**P: h2 dhe h4 japin të njëjtat vlera. Ku është dallimi?**
➜ Te **sa herët** e zbulojnë rrugën pa dalje. h2 shikon vetëm nëse ndonjë rresht është **tani** bosh. h4 ndjek zinxhirin dhe kontrollon kolonat, prandaj e zbulon shumë më herët. 15/16 kundrejt 12/16.

**P: Si e zgjodhët heuristikën më të mirë?**
➜ Me eksperimente në **16 tabela**, me **2 matje**: sa tabela zgjidhi dhe sa hapa u deshën. h4: 15/16 me më pak se gjysmën e hapave të h1.

**P: Pse heuristika s'e garanton zgjidhjen më të mirë?**
➜ Sepse është **hamendje**. Nëse mbivlerëson, A\* mund të anashkalojë rrugën më të mirë. Garancia ekziston **vetëm** kur heuristika është admissible.

**P: Pse s'mjafton h1?**
➜ Me h1, f = N për **çdo** nyje, kështu që A\* s'i dallon nyjet. Dhe s'i njeh rrugët pa dalje.

### SAT

**P: Çka është SAT?**
➜ Problemi shkruhet si **rregulla po/jo** (klauzola), dhe një **SAT solver** gjen nëse ka caktim që i plotëson të gjitha. Nëse s'ka, e **vërteton** (UNSAT).

**P: Si ju ndihmoi SAT?**
➜ S'e shkruam algoritmin vetë. Vetëm e **përkthyem problemin**: 1000 variabla "a ulet i në t", dhe solver-i e gjeti planin menjëherë.

**P: Çka janë variablat?**
➜ **x(i,t)** = "a ulet mysafiri i në tavolinën t?", **1000** variabla (tabelë 100 × 10). i dhe t janë vetëm indekset.

**P: Çka është CNF?**
➜ Forma standarde: klauzola të lidhura me **DHE**, ku çdo klauzolë ka kushte me **OSE**. Formula vlen vetëm nëse vlen çdo klauzolë.

**P: Çka del si output?**
➜ **SAT** + vlerat po/jo, nga të cilat lexojmë planin (kush ulet ku). Ose **UNSAT**: s'ka zgjidhje, e vërtetuar.

**P: Si vendos solver-i ku ulet një mysafir?**
➜ **Vendim** (hamendje: A në tavolinën 1) → **unit propagation** (nxjerr vetë çka detyrohet: armiku jo aty, çifti aty) → nëse del kontradiktë, **kthehet mbrapa** dhe mëson nga gabimi.

**P: Çka është unit propagation?**
➜ Kur në një rregull ka mbetur vetëm **një mundësi**, ajo caktohet automatikisht. P.sh. "A në 1 OSE A në 2". Nëse A s'është në 2, atëherë A është në 1.

**P: Pse thyerja e simetrisë?**
➜ Tavolinat janë identike, prandaj çdo zgjidhje ka **miliona kopje** (10!). Solver-i humb kohë me to. I numërojmë tavolinat me radhë (M1 gjithmonë në tavolinën 1), dhe mbetet **një kopje**. "11 armiq": TIMEOUT → menjëherë.

**P: A humbni zgjidhje me simetrinë?**
➜ **Jo.** Çdo zgjidhje mund të **riemërtohet**, dhe rregullat s'varen nga numri i tavolinës.

**P: SAT kundrejt CSP?**
➜ SAT është **rast i veçantë** i CSP-së: vetëm po/jo dhe vetëm klauzola. CSP lejon vlera çfarëdo (1–9) dhe rregulla më të pasura (të gjitha të ndryshme, shuma = S).

**P: Pse s'mund të zgjidhen të gjitha problemet me SAT?**
➜ **PO/JO**: s'mund të thotë cila zgjidhje është më e mira (optimizimi). **GJIGANTE**: numrat dhe renditjet japin formula shumë të mëdha. **KOHË**: SAT është NP-complete dhe mund të zgjasë shumë (TIMEOUT).

### CSP

**P: Çka është CSP?**
➜ Constraint Satisfaction **Problem**: **variabla + domene + rregulla**. Te Sudoku: 81 katrorë, 1–9, pa përsëritje dhe shumat e kafazeve.

**P: Çka është backtracking?**
➜ Provo një vlerë dhe vazhdo. Kur ngec, **kthehu mbrapa** dhe provo vlerën tjetër.

**P: Çka shton forward checking?**
➜ Pas çdo vendimi **fshin vlerën nga fqinjët**. Nëse ndonjë fqinj mbetet pa mundësi, kthehet **menjëherë**. Gabimi zbulohet më herët.

**P: Çka është MRV?**
➜ Minimum Remaining Values: fillo me katrorin që ka **më pak mundësi**, që dështimet të zbulohen sa më herët.

**P: Pse kombinimet e kafazeve ndihmuan kaq shumë?**
➜ E kthejnë shumën në kufizim **që në fillim**. P.sh. 2 katrorë me shumë 3 mund të kenë vetëm {1, 2}. Expert: nga mbi gjysmë milioni në **307** hapa.

### Torso

**P: Çka është Torso?**
➜ Gjej **renditjen e nyjeve** të grafit. Çdo nyje i lidh fqinjët që vijnë pas saj. Torso janë nyjet pas pragut t. Duam torso **të madhe** me **gjerësi të vogël**. Gara e ESA-s.

**P: Input dhe output?**
➜ **Input:** grafi (easy 1 357, medium 1 399, hard 2 426 nyje). **Output:** **renditja + t**, deri në 20.

**P: Çka është decision vector?**
➜ Vetë zgjidhja: **x = [p₁ … pₙ, t]**, renditja e nyjeve + pragu.

**P: Objektivat?**
➜ **Madhësia** e torsos (max) dhe **gjerësia** (min). Kundërshtojnë njëri-tjetrin.

**P: Vështirësia?**
➜ **n!** renditje (mbi 7 000 shifra te hard), **dy qëllime** në konflikt, **graf i madh** (254 mijë brinjë).

**P: Pse local search e jo A\*/CSP?**
➜ Çdo renditje është e vlefshme, prandaj kjo është **optimizim**. Kërkojmë **më të mirën brenda kohës**, jo "a ka zgjidhje". Dhe n! s'mund të provohet.

**P: Çka është 501?**
➜ Rregull i ESA-s: nëse ndonjë nyje ka mbi 500 lidhje, gjerësia bëhet **501**, pra zgjidhja **penalizohet** (s'hidhet).

**P: Pareto frontier?**
➜ Kompromiset më të mira: zgjidhjet ku s'mund ta përmirësosh njërin objektiv pa e përkeqësuar tjetrin. Dorëzuam 20.

**P: Hypervolume?**
➜ **Sipërfaqja** që mbulon fronti. Sa më e madhe, aq më mirë. E bën frontin një numër.

**P: Pse score-i me minus?**
➜ ESA **minimizon** (sa më i vogël aq më mirë). HV e duam të madh, prandaj **−HV**. Sa më negativ, aq më mirë.

**P: Cilat algoritme?**
➜ Fillimi me **min-degree** (nyjet me pak fqinj në fillim). Pastaj:
- **HC**: vetëm të mirat, ngec në optimum lokal;
- **SA**: edhe të këqijat, me probabilitet sipas temperaturës, që ulet me kohën;
- **ILS**: HC → goditje me 8 ndryshime → HC;
- **GA**: 20 zgjidhje, crossover + mutacion.

**P: HC kundrejt SA?**
➜ HC pranon **vetëm** të mirat dhe ngec në **optimum lokal**. SA pranon gjithmonë të mirat dhe **ndonjëherë të këqijat** (shpesh në fillim, rrallë në fund), prandaj del nga optimumi lokal.

**P: Pse dështoi SA te hard?**
➜ Gjerësia fillestare ishte **499**. Disa ndryshime kalonin 500 dhe rezultati binte shumë. Temperatura **llogaritet në fillim** nga këto rënie, prandaj doli shumë e lartë. SA pranonte **pothuajse çdo gjë** dhe s'përparoi.

**P: Pse GA ishte më i dobëti?**
➜ Çdo fëmijë vlerësohet **nga fillimi** (~85 ms, kundrejt ~3 ms te HC). Te hard bëri ~3 000 vlerësime kundrejt ~73 000. Dhe crossover-i e prish renditjen.

**P: Si e dini që rezultati është i mirë?**
➜ Tre krahasime: me **zgjidhjen fillestare** (+13% te hard), me **kufirin teorik** (98.9% te easy), me **renditjen e garës** (99.6% e më të mirit te easy).

**P: Ku i keni ruajtur rezultatet?**
➜ Çdo algoritëm i ruan pikat më të mira në një **arkiv**. I bashkuam arkivat dhe zgjodhëm 20 pikat më të mira. Tabelat dhe grafikët janë në `results/`, dorëzimet në `submissions/` (JSON i ESA-s). U ekzekutua në **Kaggle**.

### Pyetje për punën

**P: Si e dini që zgjidhjet janë të sakta?**
➜ **Kontroll i pavarur nga algoritmi.** P.sh. plani i uljes kontrollohet direkt, pa formulën. Te Torso: shembulli zyrtar (madhësia 4, gjerësia 2) + 200 grafe të rastit.

**P: Cilat ishin kufizimet?**
➜ **48, SA, 2**: tabela zyrtare 48×48 s'u zgjidh (edhe me h4); SA dështoi te hard; vetëm 2 ekzekutime për algoritëm. Përmirësimi: temperaturë më e ulët te SA, më shumë ekzekutime.

**P: Çka mësuat nga detyra?**
➜ Fitimi më i madh s'erdhi nga algoritmi, por nga **njohuria për problemin**: matching-u, simetria, kombinimet e kafazeve, min-degree. Dhe ideja e përbashkët: **zbulo herët rrugët pa dalje**.

---

## 6. Kur s'e di përgjigjen

1. **Përsërite pyetjen** me fjalët e tua: "Nëse e kuptoj mirë, po pyetni për…"
2. **"Ideja e përgjithshme është…"**
3. **"Mendoj se… sepse…"**
4. **Jep shembull:** tabela 4×4, 11 armiq, kafazi me shumë 3, ylli me 5 nyje.
5. Te kodi: **Ctrl+F `def` + emri**, dhe lexo komentin në fillim të funksionit.
6. **Mos shpik, mos hesht.**

**Suksese! 🍀**
