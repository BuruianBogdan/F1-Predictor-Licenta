# Jurnalul versiunilor și al acurateței

Aici notăm, pentru fiecare versiune, ce am schimbat, de ce și ce s-a întâmplat cu acuratețea.

## Cum măsurăm

Pentru fiecare cursă din 2022–2025, modelul primește doar informații de dinaintea ei. Apoi comparăm predicția cu rezultatul real. Sunt **92 de curse**, aceleași pentru toate versiunile.

Exemplu: pentru cursele din 2024, modelul învață din 2014–2022, își reglează probabilitățile pe 2023 și abia apoi este testat pe 2024.

| Măsură | Întrebarea la care răspunde | Mai bine înseamnă |
|---|---|---|
| Câștigător ghicit | În câte curse a câștigat favoritul nostru? | mai mare |
| Câștigător în primii 3 | În câte curse era câștigătorul printre primii noștri 3? | mai mare |
| Podium ghicit | Câți dintre cei 3 piloți de pe podium i-am nimerit? | mai mare |
| Top 10 ghicit | Câți dintre cei 10 piloți i-am nimerit? | mai mare |
| Eroare de poziție | Cu câte locuri greșim, în medie, pentru un pilot? | mai mic |

Sezonul 2026 rămâne neatins pentru verificarea finală. Dacă l-am consulta la fiecare pas, am ajunge să alegem modelul care se potrivește întâmplător cu el.

## Ce fișiere aparțin fiecărei versiuni

Căile sunt cele de după reorganizare. Fiecare folder `docs/evaluare/V…` conține același set de rezultate:

- `rezultate.md`: tabelele, pe înțelesul cititorului;
- `metrici.json`: aceleași cifre, pentru programe;
- `curse.csv`: rezultatul fiecărei curse și al fiecărui model.

| Versiune | Fișiere create | Fișiere modificate |
|---|---|---|
| V1 | `docs/evaluare/V1/` (cele 3 rezultate)<br>`docs/evaluare/raport-versiuni.md`<br>`scripts/models/evaluate_version.py` | `README.md`<br>`backend-python/services/news/news_service.py` (pornirea pe Windows) |
| V2 | `docs/evaluare/V2/` (cele 3 rezultate) | `backend-python/ml/feature_engineering.py`<br>`backend-python/data_sources/timing/source_catalog.py`<br>`backend-python/tests/predictions/test_feature_engineering.py` |
| V3 | `docs/evaluare/V3/` (cele 3 rezultate și `stabilitate.csv`)<br>`scripts/models/check_stability.py` | `backend-python/ml/race_model.py`<br>`scripts/models/evaluate_version.py`<br>`backend-python/requirements-dev.txt`<br>`backend-python/tests/predictions/test_feature_engineering.py` |
| Reorganizare | `docs/README.md`<br>`backend-python/pyproject.toml`<br>câte un `_bootstrap.py` în folderele din `scripts` | aproape toate fișierele au fost mutate sau aranjate, fără schimbări de rezultate |
| V4a | `docs/evaluare/V4a/` (cele 3 rezultate) | `backend-python/ml/feature_engineering.py`<br>`backend-python/ml/race_model.py`<br>`backend-python/ml/baseline.py`<br>`backend-python/ml/training.py`<br>`backend-python/services/predictions/prediction_service.py`<br>`scripts/models/evaluate_version.py`<br>`backend-python/tests/predictions/test_prediction_no_leakage.py` |

## V1: varianta de pornire

**Data:** 30 decembrie 2026. **Schimbări la model:** niciuna. Este reperul cu care comparăm tot ce urmează.

### Înainte de weekend

| Ce măsurăm | Formulă simplă | Regresie logistică (în aplicație) | Gradient boosting |
|---|---:|---:|---:|
| Câștigător ghicit | 45,7% (42 din 92) | 50,0% (46 din 92) | 53,3% (49 din 92) |
| Câștigător în primii 3 | 72,8% | 79,3% | 73,9% |
| Podium ghicit | 53,3% | 57,2% | 55,8% |
| Top 10 ghicit | 74,2% | 75,1% | 73,9% |
| Eroare de poziție | 3,89 locuri | 3,90 locuri | 4,02 locuri |

### După calificări

| Ce măsurăm | Formulă simplă | Regresie logistică (în aplicație) | Gradient boosting |
|---|---:|---:|---:|
| Câștigător ghicit | 53,3% (49 din 92) | 53,3% (49 din 92) | 57,6% (53 din 92) |
| Câștigător în primii 3 | 81,5% | 85,9% | 88,0% |
| Podium ghicit | 60,5% | 65,9% | 62,3% |
| Top 10 ghicit | 77,0% | 78,7% | 77,0% |
| Eroare de poziție | 3,55 locuri | 3,27 locuri | 3,61 locuri |

### Ce înseamnă

- Calificările ajută: toate cele trei metode ghicesc mai multe podiumuri după ele.
- Niciun model nu este clar cel mai bun. Gradient boosting ghicește mai des câștigătorul, iar regresia logistică ordonează mai bine piloții după calificări.
- Cu 92 de curse, marja este de aproximativ ±10 puncte procentuale. O diferență de câteva puncte poate fi întâmplătoare.
- Sezonul contează mult: în 2023 favoritul a câștigat aproape mereu, iar 2024 și 2025 au fost mult mai greu de prezis.
- Rezultatele sunt foarte apropiate de raportul din octombrie 2026. Diferența maximă la câștigător ghicit este de două curse din 92. Datele au fost descărcate din nou, iar versiunile bibliotecilor pot diferi.

### Problemă găsită (corectată în V2)

Până în 2022, sursa nota „+1 Lap” pentru un pilot care termina cu un tur în minus. Din 2023 notează „Lapped”, iar programul nu recunoaște acest cuvânt și îl socotește abandon.

Sunt afectate **443 de rezultate** din 2023–2026, dintre care 297 în sezoanele de test 2023–2025. V1 păstrează intenționat eroarea, ca să putem măsura efectul corectării ei.

### Ce s-a făcut la acest pas

1. Au fost importate sezoanele 2014–2025. Baza are acum 275 de curse și 5.611 rezultate, inclusiv 2026.
2. A fost creat `scripts/models/evaluate_version.py`, care măsoară la fel fiecare versiune.
3. Au fost antrenate modelele folosite de aplicație.
4. README-ul a fost tradus în română.
5. Testele backend: 254 trecute, 1 sărit.

Măsurătorile complete sunt în [V1/rezultate.md](V1/rezultate.md), iar rezultatul fiecărei curse în [V1/curse.csv](V1/curse.csv).

## V2: corectarea abandonurilor

**Data:** 30 decembrie 2026. **Singura schimbare la model:** „Lapped” este recunoscut drept cursă terminată.

### Efectul asupra datelor

| Sezon | Rata abandonurilor în V1 | Rata abandonurilor în V2 |
|---|---:|---:|
| 2022 (neafectat) | 16,8% | 16,8% |
| 2023 | 30,9% | 15,0% |
| 2024 | 39,9% | 11,1% |
| 2025 | 30,9% | 12,3% |
| 2026 | 48,2% | 19,4% |

Rata include și piloții care nu au luat startul sau au fost descalificați. După corectare, valorile sunt comparabile cu cele din 2014–2022.

### Efectul asupra acurateței

Fiecare celulă arată V1 → V2.

**Înainte de weekend**

| Ce măsurăm | Regresie logistică (în aplicație) | Gradient boosting |
|---|---:|---:|
| Câștigător ghicit | 50,0% → 47,8% (46 → 44 curse) | 53,3% → 52,2% (49 → 48 curse) |
| Podium ghicit | 57,2% → 55,8% | 55,8% → 56,9% |
| Top 10 ghicit | 75,1% → 74,9% | 73,9% → 74,9% |
| Eroare de poziție | 3,90 → **3,78 locuri** | 4,02 → **3,93 locuri** |

**După calificări**

| Ce măsurăm | Regresie logistică (în aplicație) | Gradient boosting |
|---|---:|---:|
| Câștigător ghicit | 53,3% → 52,2% (49 → 48 curse) | 57,6% → 56,5% (53 → 52 curse) |
| Podium ghicit | 65,9% → 66,3% | 62,3% → 62,3% |
| Top 10 ghicit | 78,7% → 79,2% | 77,0% → 77,6% |
| Eroare de poziție | 3,27 → 3,25 locuri | 3,61 → 3,58 locuri |

### Ce înseamnă

- **Ordonarea piloților s-a îmbunătățit puțin.** Eroarea de poziție scade la ambele modele învățate. Înainte de weekend, intervalul de 95% exclude zero pentru amândouă.
- **Câștigătorul este ghicit cu una sau două curse mai rar.** Pentru 92 de curse, diferența este neconcludentă: poate fi întâmplare.
- **Era de așteptat un efect mai mic asupra câștigătorului.** Favoriții pierd rar un tur, deci eroarea îi afecta mai ales pe piloții din a doua jumătate a clasamentului.
- S-au făcut 30 de comparații, fără corecție pentru numărul lor. Câteva pot părea semnificative din întâmplare.

**Decizie: păstrăm V2.** Datele de intrare sunt acum corecte. Nu ar fi corect să păstrăm o eroare cunoscută doar pentru că a nimerit două curse în plus. V2 devine noul reper.

### Ce s-a făcut la acest pas

1. A fost corectată funcția `is_finished` și a fost extins testul ei automat.
2. Aceeași corecție a fost aplicată în Race Control, la importul reluărilor din FastF1. Reluările salvate anterior în cache nu se modifică singure. Această corecție nu influențează cifrele de mai sus.
3. Modelele aplicației au fost reantrenate. Cele din V1 sunt păstrate local în `backend-python/data/models/V1`.
4. Testele backend: 254 trecute, 1 sărit.

Măsurătorile complete și toate comparațiile sunt în [V2/rezultate.md](V2/rezultate.md).

## V3: XGBoost și o rețea neuronală simplă

**Data:** 30 decembrie 2026. **Schimbarea:** două modele noi, antrenate pe exact aceleași informații ca în V2. Modelele vechi dau rezultate identice cu V2, deci diferențele vin numai de la tipul modelului.

- **XGBoost:** 300 de arbori mici de decizie, construiți pe rând. Fiecare încearcă să corecteze greșelile celor dinainte.
- **Rețea neuronală:** un strat cu 16 neuroni. Folosim media a cinci rețele, ca rezultatul să depindă mai puțin de pornirea aleatoare.

Setările au fost alese înainte de test și nu au fost ajustate după rezultate. O căutare a setărilor pe date separate ar putea schimba ordinea modelelor.

### Înainte de weekend

| Ce măsurăm | Regresie logistică (în aplicație) | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|
| Câștigător ghicit | 47,8% (44) | 52,2% (48) | 51,1% (47) | 51,1% (47) |
| Câștigător în primii 3 | 78,3% | 75,0% | 78,3% | 77,2% |
| Podium ghicit | 55,8% | 56,9% | 55,4% | 55,1% |
| Top 10 ghicit | 74,9% | 74,9% | 75,2% | 75,4% |
| Eroare de poziție | **3,78 locuri** | 3,93 locuri | 3,95 locuri | 3,79 locuri |

### După calificări

| Ce măsurăm | Regresie logistică (în aplicație) | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|
| Câștigător ghicit | 52,2% (48) | 56,5% (52) | **57,6% (53)** | 53,3% (49) |
| Câștigător în primii 3 | 84,8% | 88,0% | **92,4%** | 82,6% |
| Podium ghicit | **66,3%** | 62,3% | 65,2% | 62,3% |
| Top 10 ghicit | 79,2% | 77,6% | 78,0% | **79,7%** |
| Eroare de poziție | **3,25 locuri** | 3,58 locuri | 3,51 locuri | 3,28 locuri |

În paranteză este numărul de curse din 92.

### Cât de stabile sunt rezultatele

XGBoost și rețeaua neuronală folosesc numere aleatoare. Am repetat testul cu alte cinci porniri:

| După calificări | Câștigător ghicit: minim – maxim | Câștigător în primii 3: minim – maxim |
|---|---:|---:|
| XGBoost | 55,4% – 58,7% | 88,0% – 92,4% |
| Rețea neuronală | 52,2% – 54,3% | 82,6% – 84,8% |

Valoarea de 92,4% pentru XGBoost este deci la limita de sus. Media celor cinci repetări este 90,2%.

### Ce înseamnă

- **XGBoost găsește cel mai bine favoriții după calificări.** Față de modelul din aplicație, avantajul la „câștigător în primii 3” trece testul de 95%. Avantajul la câștigătorul exact este neconcludent.
- **Regresia logistică ordonează mai bine toți piloții decât XGBoost.** Eroarea de poziție este mai mică la ambele momente, iar intervalul de 95% exclude zero.
- **Rețeaua neuronală este apropiată de regresia logistică**, dar ghicește mai slab podiumul după calificări. Datele puține pot fi o explicație.
- S-au făcut 40 de comparații cu modelul din aplicație, fără corecție pentru numărul lor. Concluziile trebuie confirmate pe 2026.

**Decizie: regresia logistică rămâne în aplicație.** Niciun model nu este mai bun la toate măsurile. XGBoost rămâne candidatul principal pentru câștigător.

Explicația posibilă: modelele sunt antrenate să recunoască câștigătorul, podiumul și top 10, nu ordinea completă. Modelul de ranking va testa direct această idee.

### Ce s-a făcut la acest pas

1. Au fost adăugate cele două modele în `backend-python/ml/race_model.py`, cu teste automate.
2. Evaluarea compară acum și modelele între ele, cursă cu cursă.
3. A fost creat `scripts/models/check_stability.py` pentru repetările de mai sus.
4. Testele backend: 259 trecute, 1 sărit.

Detalii: [V3/rezultate.md](V3/rezultate.md) și [V3/stabilitate.csv](V3/stabilitate.csv).

## Reorganizarea proiectului (fără schimbări la model)

**Data:** 30 decembrie 2026.

- Codul, scripturile și documentele au fost grupate pe teme. [Harta proiectului](../README.md) arată unde se găsește fiecare parte.
- Codul Python a fost aranjat automat, cu o singură instrucțiune pe rând.
- Folderul dublu `frontend-java/frontend-java` a devenit `frontend-java`.
- XGBoost folosește acum un număr fix de fire de execuție. Înainte, rezultatul putea diferi ușor între calculatoare.

**Verificare:** codul vechi și cel nou au dat rezultate identice la toate cele 5 modele, pe toate cele 92 de curse. Cele 47 de răspunsuri API verificate au rămas la fel, în afara orei și a identificatorilor generați aleator. Cifrele V1–V3 rămân valabile.

## V4a: grila oficială de start

**Data:** 30 decembrie 2026. **Schimbarea:** un al treilea moment al predicției, „după publicarea grilei”. Modelul primește în plus:

- locul real de start;
- câte locuri a pierdut pilotul față de calificări;
- dacă pornește de la boxe.

Celelalte două momente nu primesc grila și dau rezultate identice cu V3.

### Rezultate: după calificări → după publicarea grilei

| Ce măsurăm | Regresie logistică (în aplicație) | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|
| Câștigător ghicit | 52,2% → 51,1% (48 → 47) | 56,5% → 57,6% (52 → 53) | 57,6% → 57,6% (53 → 53) | 53,3% → 53,3% (49 → 49) |
| Câștigător în primii 3 | 84,8% → 83,7% | 88,0% → 88,0% | 92,4% → 90,2% | 82,6% → 84,8% |
| Podium ghicit | 66,3% → 66,3% | 62,3% → **65,6%** | 65,2% → 65,9% | 62,3% → 64,9% |
| Top 10 ghicit | 79,2% → 79,1% | 77,6% → 78,3% | 78,0% → 78,7% | 79,7% → 79,2% |
| Eroare de poziție | 3,25 → 3,24 locuri | 3,58 → **3,49 locuri** | 3,51 → 3,48 locuri | 3,28 → 3,26 locuri |

În paranteză este numărul de curse din 92.

### Ce înseamnă

- **Grila nu ajută la ghicirea câștigătorului.** Diferențele sunt de cel mult o cursă din 92.
- **Ordinea piloților se îmbunătățește foarte puțin.** Eroarea de poziție scade la toate modelele, dar efectul este clar doar la gradient boosting, care ghicește mai bine și podiumul.
- **Nici în cele 33 de curse cu penalizări mari nu apare un avantaj clar.** Sunt prea puține curse pentru o concluzie sigură.
- **O explicație posibilă:** calificările spun deja cât de rapid este pilotul, iar cei rapizi recuperează adesea locurile pierdute.
- La rețeaua neuronală, avantajul la podium este la limită. S-au făcut 25 de comparații pentru toate cursele și încă 25 pentru cursele cu penalizări, fără corecție.

**Decizie: grila rămâne doar în evaluare.** Nu o activăm în aplicație, fiindcă modelul folosit acolo nu câștigă nimic clar. O păstrăm ca informație disponibilă pentru modelul de ranking.

### Limitări

- Sursa istorică oferă grila finală. Ea poate include schimbări făcute cu puțin timp înainte de start.
- „Grila 0” înseamnă de obicei start de la boxe. Din cele 52 de cazuri până în 2025, 3 sunt piloți retrași înainte de cursă.

### Verificare

Un test automat schimbă poziția finală, punctele și statutul cursei prezise și confirmă că informațiile modelului rămân aceleași. Testele backend: 262 trecute, 1 sărit.

Detalii: [V4a/rezultate.md](V4a/rezultate.md).

## Pașii următori

| Versiune | Schimbare | Întrebarea |
|---|---|---|
| V4b | Ritmul și tururile din antrenamente, prin FastF1 | Ajută viteza din weekendul curent? |
| V4c | Prognoza meteo | Ajută riscul de ploaie? |
| V5 | Model de ranking | Ordonează mai bine toți piloții? |
| V6 | TabPFN | Ajută un model preantrenat pentru tabele? |
| Final | Verificare pe 2026 | Se confirmă alegerea pe un sezon nefolosit? |

Pentru meteo trebuie folosită **prognoza publicată înainte de cursă**, nu vremea măsurată în timpul ei. Altfel, modelul ar primi informații din viitor. Înainte de V4c verificăm din ce an există prognoze arhivate.

Traducerea interfeței și a restului documentației se face separat, ca să nu se amestece cu schimbările modelului.
