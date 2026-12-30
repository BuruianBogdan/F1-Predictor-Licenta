# Live Race Outcome Probabilities v1 — raport final

Verificare: 2026-10-14T20:51:33.105131+00:00. Flask :5000 și Spring :8090 rulează local. [Deschide Race Control](http://127.0.0.1:8090/race-control/210?session=R).

## A. Repository

Branch: `codex/live-outcome-probabilities`. HEAD inițial și final: `53f611ec9f0817931eba713b22724fb8f8e5dd71`. Implementarea este în working tree, fără commituri sau publicare GitHub. Auditul a pornit de la main curat. Noul model citește datele oficiale; nu există migrare sau scriere de rezultate prin serviciile outcome.

Fișiere modificate:

- `README.md`
- `backend-python/.env.example`
- `backend-python/services/race_control_results.py`
- `backend-python/services/race_control_service.py`
- `backend-python/services/race_strategy_service.py`
- `docs/API.md`
- `docs/LIVE_BROWSER_VERIFICATION.json`
- `docs/LIVE_COMPLETION_BROWSER.json`
- `docs/RACE_CONTROL.md`
- `docs/RACE_CONTROL_VERIFICATION.json`
- `docs/RACE_STRATEGY.md`
- `docs/RACE_STRATEGY_VERIFICATION.json`
- `docs/TESTING.md`
- `docs/THESIS_NOTES.md`
- `docs/screenshots/race-control-desktop.png`
- `docs/screenshots/race-control-gp-start.png`
- `docs/screenshots/race-control-gp-winner.png`
- `docs/screenshots/race-control-mobile.png`
- `docs/screenshots/race-control-session-leader.png`
- `docs/screenshots/race-control-smooth-map.png`
- `docs/screenshots/race-control-standalone.png`
- `docs/screenshots/race-control-start.png`
- `docs/screenshots/race-control-strategy-desktop.png`
- `docs/screenshots/race-control-strategy-mobile.png`
- `docs/screenshots/race-control-tyres-incident.png`
- `docs/screenshots/timing-diagnostics-desktop.png`
- `docs/screenshots/timing-diagnostics-mobile.png`
- `docs/screenshots/timing-projection-desktop.png`
- `frontend-java/frontend-java/src/main/resources/static/css/race-control.css`
- `frontend-java/frontend-java/src/main/resources/static/js/race-control.js`
- `frontend-java/frontend-java/src/main/resources/templates/race-control.html`
- `frontend-java/frontend-java/src/test/java/com/f1predictor/frontendjava/FrontendRenderingTests.java`
- `scripts/verify_live_completion_browser.py`
- `scripts/verify_race_control.py`

Fișiere create:

- `backend-python/services/live_outcome_features.py`
- `backend-python/services/live_outcome_service.py`
- `backend-python/services/live_outcome_simulation.py`
- `backend-python/tests/test_live_outcomes.py`
- `docs/LIVE_OUTCOME_API.md`
- `docs/LIVE_OUTCOME_ARCHITECTURE.md`
- `docs/LIVE_OUTCOME_AUDIT.md`
- `docs/LIVE_OUTCOME_COMPLETION_REPORT.md`
- `docs/LIVE_OUTCOME_EVALUATION.md`
- `docs/LIVE_OUTCOME_FEATURES.md`
- `docs/LIVE_OUTCOME_LIMITATIONS.md`
- `docs/LIVE_OUTCOME_MODEL.md`
- `docs/LIVE_OUTCOME_UI.md`
- `docs/evaluation/LIVE_OUTCOME_BACKTEST.json`
- `docs/evaluation/LIVE_OUTCOME_BROWSER.json`
- `docs/evaluation/LIVE_OUTCOME_PERFORMANCE.json`
- `docs/evaluation/LIVE_OUTCOME_RELIABILITY.png`
- `docs/evaluation/LIVE_OUTCOME_RELIABILITY.svg`
- `docs/evaluation/LIVE_OUTCOME_VERIFICATION.json`
- `docs/screenshots/live-outcomes-desktop.png`
- `docs/screenshots/live-outcomes-mobile.png`
- `frontend-java/frontend-java/src/main/resources/static/js/race-control-outcomes.js`
- `scripts/backtest_live_outcomes.py`
- `scripts/plot_live_outcome_evaluation.py`
- `scripts/tests/race-control-outcomes.test.js`
- `scripts/verify_live_outcome_browser.py`
- `scripts/verify_live_outcome_performance.py`

Cache-urile suplimentare de evaluare sunt locale și ignorate de Git. Capturile de regresie au fost regenerate; benchmarkul vechi este păstrat.

## B. Model

Trei componente noi separă features, simularea comună și workerul/cache-ul. Monte Carlo folosește 1.800 de scenarii, seed 42, configurație și snapshot versionate. Construiește o distribuție comună a pozițiilor clasificate pentru întregul pluton; Win/P3/P10/Points provin din aceleași scenarii. Expected position este condiționat de clasificare. GP folosește Top10; Sprint 2021 Top3, Sprint modern Top8. Fără bonus fastest lap după 2024. Expected points GP 2019–2024 este null deoarece bonusul viitor nu este simulat.

Features: poziție, gap, tururi complete/rămase, ritm curat și consistență, stint/compus/vârstă/degradare, pit loss, flag, penalizări explicite și vreme observată. Hazardul abandonurilor este estimat pe 104 GP din 2019–2023 (378 abandonuri / 113.344 car-laps). DNF poate fi clasificat și puncta; DNS/DSQ nu ocupă poziții clasificate. Intrări critice insuficiente păstrează lista, dar refuză procente. Imputările din pluton sunt etichetate și lărgesc incertitudinea. Priorurile pre-race doar de victorie au fost investigate și nu sunt transformate într-un clasament probabilistic inventat.

Nu intră în features rezultatul final, opririle reale viitoare sau date publicate ulterior momentului selectat. GPS/telemetria nu sunt sintetizate. TRACK CLEAR închide acum corect SC/VSC în parserul comun, reparând lipsa ritmului curat după neutralizare. [Model](../race-control/estimare-rezultat/model.md), [features](../race-control/estimare-rezultat/informatii-folosite.md), [arhitectură](../race-control/estimare-rezultat/arhitectura.md).

## C. Frontend

LIVE RACE PROBABILITIES apare imediat sub Weekend Session, înaintea hărții, în pagina existentă. Tabelul conține întregul pluton, patru piețe, poziția medie și trend. Permite sortare, filtru și selecție prin funcția existentă de urmărire a pilotului. Mobil: Win/Points compacte, restul coloanelor extensibile în tabel; verificat la 320/390/768/1440/1920px.

Frame-ul existent actualizează panoul (~1,3 secunde), fără endpoint periodic suplimentar. Seek/session switch șterge imediat datele vechi; pause păstrează timpul și poate colecta rezultatul workerului. Nu se reutilizează o estimare viitoare la un cutoff anterior. STALE etichetează valorile vechi; lipsa câmpului opțional golește panoul. Timestampurile, modelul, punctajul Sprint și avertismentul experimental sunt vizibile. Rezultatul publicat complet este distinct de estimare.

Map/tower, telemetry, wear, incidente, proiecția campionatului, fereastra separată, fullscreen și Tools → Update all sessions rămân funcționale. [UI](../race-control/estimare-rezultat/interfata.md), [desktop](../screenshots/live-outcomes-desktop.png), [mobil](../screenshots/live-outcomes-mobile.png).

## D. Evaluare

11 sesiuni reale 2024/2026 × cinci cutoff-uri între startul observat și steagul în carouri: **49/55 estimări**, șase refuzuri pentru date insuficiente. Sunt incluse Sprint, ploaie, neutralizări și abandonuri. Win Top1: **59.2%**; Top3: **93.9%**; Brier multiclasă: **0.6536**; log loss: **1.4189**. Top10 Brier: **0.1211**; Points Brier: **0.1196**.

Pe 49 momente comune, liderul curent este mai bun la Top1 (71.4% față de 59.2%) și Brier pentru câștigător. Pe 31 momente comune cu vechea strategie, noul Top1 este 61.3%, față de 54.8%. Top10/Points Brier îmbunătățesc ordinea curentă pe aceleași etichete; aceasta nu demonstrează superioritate generală.

Calibrare **NOT_VALIDATED**. Fără optimizare sau calibrare pe test. Sunt raportate reliability diagrams, ECE, AUC/average precision descriptive, FP/FN și progres. Cutoff-urile/piloții sunt corelați; întârzierile originale ale publicării nu sunt reconstructibile. [Evaluare completă](../race-control/estimare-rezultat/evaluare.md), [JSON reproductibil](../evaluare/rapoarte-initiale/live-outcome-backtest.json).

## E. Performanță

Simulare mediană: **21.72 ms** / 1.800 de scenarii, **52.73 ms** / 5.000. Cinci seed-uri/configurație: deviația maximă Win 1.62 pp, respectiv 0.53 pp. Configurația implicită rămâne 1.800; reducerea zgomotului Monte Carlo nu demonstrează calibrare sau acuratețe empirică.

12 frame-uri HTTP reale: mediană **49.55 ms**, p95 nearest-rank **59.16 ms**, payload median 142,590 bytes. Două viewers / 40 accesări: cache median 0.163 ms, p95 0.187 ms, un singur calcul identic. Workerul rulează în afara feed lock.

LRU implicit 64, pending maxim 4, worker unic. Stress cu limită 8: 53 hits, 13 misses, 13 calcule, 293 reutilizări pending, zero erori; cache final 8/8. Alocări Python urmărite: 667,220 bytes reținute / 3,891,222 peak; acestea nu sunt RSS total al aplicației. [Performanță](../evaluare/rapoarte-initiale/live-outcome-performance.json), [browser/HTTP](../evaluare/rapoarte-initiale/live-outcome-browser.json).

## F. Teste

| Verificare | Comandă | Rezultat final |
|---|---|---|
| Backend + Selenium local | `RUN_SELENIUM=1 backend-python/.venv/bin/python -m pytest backend-python/tests -q` | 226 passed, fără skip |
| Java/Spring | `cd frontend-java/frontend-java && ./mvnw -B test package` | 33 passed, BUILD SUCCESS |
| JavaScript | `node --test scripts/tests/*.test.js` | 14 passed |
| Outcome Chrome E2E | `backend-python/.venv/bin/python scripts/verify_live_outcome_browser.py` | 25 verificări, zero console errors |
| Istoric | `backend-python/.venv/bin/python scripts/backtest_live_outcomes.py` | 11 sesiuni, 55 cutoff-uri |
| Performanță | `backend-python/.venv/bin/python scripts/verify_live_outcome_performance.py` | PASS |
| Reliability | `backend-python/.venv/bin/python scripts/plot_live_outcome_evaluation.py` | PNG/SVG reale |
| Regresie `LIVE_COMPLETION_BROWSER.json` | raport JSON regenerat | 27 verificări, zero console errors |
| Regresie `LIVE_BROWSER_VERIFICATION.json` | raport JSON regenerat | 8 verificări, zero console errors |
| Regresie `RACE_CONTROL_VERIFICATION.json` | raport JSON regenerat | 12 verificări, zero console errors |
| Regresie `RACE_STRATEGY_VERIFICATION.json` | raport JSON regenerat | 9 verificări, zero console errors |

Scripturi de regresie: `verify_live_completion_browser.py` (27 scenarii, inclusiv timeout de 20 secunde și pagehide), `verify_timing_integration.py` (8), `verify_race_control.py` (12), `verify_race_control_strategy.py` (9). Se execută cu `backend-python/.venv/bin/python`, cu serverele pornite. `git diff --check` și compilarea Python au trecut; scanarea tiparelor de chei API/private în fișierele schimbate nu a găsit secrete.

În timpul verificării au fost corectate: estimarea veche vizibilă după seek înapoi, sampling-ul după finalul real al cursei, SC rămas după TRACK CLEAR, izolarea cache-ului de prior GP/Sprint, DNF sub 90%, prioritatea DSQ și penalty served. Un fixture cu input neschimbat și un click Selenium ascuns de navbar au fost corectate. Selenium fără acces la socket a fost rerulat cu permisiunile necesare. **Nu există eșecuri finale sau verificări offline obligatorii neexecutate.**

## G. Status final

**IMPLEMENTED · TESTED_OFFLINE · VERIFIED_HISTORICAL · VERIFIED_BROWSER · PENDING_LIVE_SESSION**.

Nu a fost observată o sesiune reală activă pentru acest upgrade. LIVE/stale/întreruperile/timeout-ul sunt testate prin fixture-uri controlate și marcate distinct. Nu declarăm VERIFIED_LIVE.

Nu sunt revendicate ca implementate: calibrare independentă validată, hazard cauzal pe pilot pentru accidente, prognoze ale viitoarelor neutralizări/meteo sau adjudecarea completă a curselor scurtate. Scenariul v1 presupune distanță completă și îl declară. Toate piețele cerute și interacțiunile principale sunt implementate. [Limitări](../race-control/estimare-rezultat/limitari.md), [inventar JSON](../evaluare/rapoarte-initiale/live-outcome-verification.json).

