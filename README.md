# F1 Predictor

Platformă de analiză și predicție pentru Formula 1, dezvoltată dintr-un proiect universitar ISS către o lucrare de licență. Partea Python se ocupă de date și statistică, iar aplicația Spring Boot afișează analiza curselor, predicțiile și performanța lor măsurată pe istoric.

![Centrul curselor](docs/screenshots/dashboard-desktop.png)

## Ce face aplicația

- Afișează sezonul curent, ultima cursă verificată și următoarea cursă programată, cu pagini pentru piloți, echipe, circuite și rezultate.
- Sincronizează rezultate, calificări, sprinturi și clasamente din Jolpica, fără să dubleze datele existente, și raportează calitatea lor.
- Prezice cursa înainte de weekend și după calificări, cu modele calibrate și cu o formulă simplă folosită ca reper.
- Simulează campionatul prin metoda Monte Carlo, păstrează istoricul predicțiilor și exportă fișiere CSV.
- Oferă Race Control: reluarea curselor, hartă, telemetrie, pneuri, incidente și estimări experimentale în timpul cursei.
- Include cote introduse manual, colectare opțională prin Selenium, știri, scenarii „what-if”, temă închisă sau deschisă și navigare în română și engleză.

## Arhitectură

```mermaid
flowchart LR
    J[Jolpica] --> S[Sincronizare la cerere]
    F[FastF1 / OpenF1] --> E[Date suplimentare opționale]
    S --> DB[(SQLite)]
    E --> DB
    DB --> FE[Informații dinaintea momentului predicției]
    FE --> ML[Formulă simplă / sklearn]
    ML --> C[Calibrare pe un sezon ulterior]
    O[Cote manuale / Selenium] --> M[Ajustare opțională cu piața]
    C --> M
    M --> P[Istoricul predicțiilor]
    P --> L[Explicație LLM opțională]
    DB --> API[API Flask :5000]
    P --> API
    L --> API
    API --> UI[Spring Boot / Thymeleaf :8090]
```

| Folder | Conținut |
|---|---|
| `backend-python` | API-ul Flask, baza de date, modelele, sursele de date și testele |
| `frontend-java` | Interfața Spring Boot și Thymeleaf |
| `scripts` | Comenzi pentru sincronizare, antrenare, evaluare și verificare |
| `docs` | Documentație, rapoarte și măsurători |

Sunt necesare Python 3.14 (versiunea verificată) și Java 17 sau mai nou (verificat cu Java 21). Maven este inclus prin `mvnw`. Versiunile exacte ale pachetelor verificate inițial sunt în [lista dependențelor](docs/arhitectura/dependente-verificate.json).

Pentru locul exact al fiecărei părți, vezi [harta proiectului](docs/README.md).

## Instalare și pornire pe Windows

Comenzile se rulează în PowerShell, din rădăcina proiectului.

```powershell
py -3.14 -m venv backend-python\.venv
backend-python\.venv\Scripts\python.exe -m pip install -r backend-python\requirements-dev.txt
if (-not (Test-Path backend-python\.env)) { Copy-Item backend-python\.env.example backend-python\.env }
New-Item -ItemType Directory -Force database
backend-python\.venv\Scripts\python.exe scripts\data\migrate_database.py
backend-python\.venv\Scripts\python.exe scripts\data\sync_f1_data.py --current
```

Terminalul 1, backend:

```powershell
backend-python\.venv\Scripts\python.exe backend-python\app.py
```

Terminalul 2, interfață:

```powershell
cd frontend-java
.\mvnw.cmd spring-boot:run
```

Apoi deschide [F1 Predictor](http://127.0.0.1:8090). Starea backendului se vede la [/health](http://127.0.0.1:5000/health).

Pe macOS și Linux se folosesc `backend-python/.venv/bin/python` și `./mvnw`. Folosește adresa `127.0.0.1`, deoarece pe macOS portul 5000 poate fi ocupat de AirPlay. Alte situații sunt descrise în [ghidul de rulare](docs/ghiduri/rulare.md).

O instalare nouă nu conține un model antrenat. Până la antrenare, interfața anunță că folosește formula simplă. Pornirea aplicației nu descarcă telemetrie și nu reantrenează modelul.

## Sincronizarea istoricului și antrenarea

```powershell
backend-python\.venv\Scripts\python.exe scripts\data\sync_f1_data.py --from 2014 --to 2026
backend-python\.venv\Scripts\python.exe scripts\data\data_quality_report.py
backend-python\.venv\Scripts\python.exe scripts\models\train_models.py --mode PRE_WEEKEND --through-season 2025
backend-python\.venv\Scripts\python.exe scripts\models\train_models.py --mode POST_QUALIFYING --through-season 2025
```

Baza de date, modelele generate, cache-ul și copiile de siguranță nu sunt incluse în Git.

## Evaluarea acurateței pe versiuni

Fiecare versiune a modelului este măsurată pe aceleași curse și comparată cu versiunea anterioară:

```powershell
backend-python\.venv\Scripts\python.exe scripts\models\evaluate_version.py --nume V2 --fata-de V1
```

Rezultatele se salvează în `docs/evaluare/<versiune>`. Raportul pe înțelesul tuturor este în [docs/evaluare/raport-versiuni.md](docs/evaluare/raport-versiuni.md).

## Metoda și evitarea scurgerii de informații

Fiecare predicție are un moment-limită: modelul primește numai date disponibile înaintea lui. Varianta „înainte de weekend” se oprește înaintea primei sesiuni, iar varianta „după calificări” adaugă doar rezultatul calificărilor. Poziția finală, punctele și statutul cursei prezise nu sunt folosite niciodată. Grila de start este folosită doar în evaluarea experimentală „după publicarea grilei”. Testele automate modifică rezultatele viitoare și verifică faptul că predicția rămâne aceeași.

Clasificatori separați estimează șansa de victorie, podium și top 10. Probabilitățile sunt calibrate pe un sezon ulterior antrenării, iar șansele de victorie sunt aduse la un total de 100% pe cursă. Ordinea finală folosește șansa de victorie, de aceea ordonarea la mijlocul clasamentului este o limitare cunoscută.

Evaluarea este cronologică: pentru testul din 2022 se antrenează pe 2014–2020 și se calibrează pe 2021, apoi fereastra avansează până la testul din 2025. Detalii: [fișa modelului](docs/model/fisa-modelului.md) și [metodologia](docs/model/metoda-de-predictie.md).

## Surse de date și integrări

- [Jolpica](https://github.com/jolpica/jolpica-f1/blob/main/docs/README.md): calendar, rezultate, calificări, sprinturi și clasamente.
- FastF1 și [OpenF1](https://openf1.org/): date de sesiune, portrete și culori de echipă, opțional. Telemetria nu este încă folosită de modelul de cursă.
- Cote: pot fi introduse manual. Colectarea prin Selenium este testată pe o pagină locală; nu este configurată nicio casă de pariuri reală. Vezi [cotele și Selenium](docs/integrari/cote-si-selenium.md).
- Explicații prin OpenAI: opționale și dezactivate implicit. Ele explică numai predicții deja calculate. Fără cheie se folosește un text determinist. Vezi [integrarea LLM](docs/integrari/explicatii-llm.md).
- Știri: articole publice colectate la 30 de minute cât timp rulează backendul. Rezumatele folosesc un model local prin Ollama. Penalizările confirmate pot aplica o ajustare experimentală, limitată. Vezi [fluxul de știri](docs/integrari/stiri.md).

## Actualizarea weekendului

Din Predicții → **Update weekend** (actualizarea weekendului) se preiau sesiunile publicate și se recalculează estimările pentru cursă, sprint și campionat. Ponderile acestor sesiuni sunt alese manual și nu au fost validate istoric. Vezi [ghidul weekendului](docs/ghiduri/actualizare-weekend.md).

Din Instrumente → **Update all sessions** (actualizarea tuturor sesiunilor) se verifică weekendul curent și se descarcă reluările publice disponibile. Vezi [ghidul sesiunilor](docs/ghiduri/actualizare-sesiuni.md).

## Race Control

Pagina `/race-control` oferă reluarea completă a sesiunilor istorice, cu poziții măsurate, telemetrie sincronizată, pneuri, incidente și diagnosticarea fluxului de date. Nu folosește abonamente plătite.

- Recepția în timpul unei sesiuni reale rămâne neconfirmată (`PENDING_LIVE_SESSION`).
- Probabilitățile din timpul cursei sunt experimentale și nevalidate. Pe 11 sesiuni istorice, modelul a ghicit câștigătorul mai rar decât regula „câștigă liderul actual”.

Detalii: [Race Control](docs/race-control/prezentare.md), [modelul din timpul cursei](docs/race-control/estimare-rezultat/model.md), [evaluarea](docs/race-control/estimare-rezultat/evaluare.md) și [limitările](docs/race-control/estimare-rezultat/limitari.md).

## Teste

```powershell
backend-python\.venv\Scripts\python.exe -m pytest backend-python\tests -q
cd frontend-java
.\mvnw.cmd test
```

Testele backend folosesc o bază de date temporară. Cu ambele servere pornite și Chrome instalat, `scripts\verification\verify_running_app.py --browser` verifică aplicația în browser; această comandă salvează predicții și cote de test.

## Configurare

Backend: `FLASK_HOST`, `FLASK_PORT`, `DATABASE_URL`, `JOLPICA_BASE_URL`, `HTTP_TIMEOUT_SECONDS`, `PREDICTION_MODE`, `RANDOM_SEED`, `CHAMPIONSHIP_SIMULATIONS`, `MARKET_ENABLED`, `MARKET_WEIGHT`, `SELENIUM_ENABLED`, `ODDS_SOURCES`, `LLM_ENABLED`, `OPENAI_MODEL`, `OPENAI_API_KEY`, `ADMIN_TOKEN`.

Interfață: `SERVER_PORT` (8090), `SERVER_ADDRESS` (127.0.0.1), `FLASK_API_BASE_URL` (http://127.0.0.1:5000), `ADMIN_TOKEN`.

Nu publica în Git fișierul `.env`, parole, chei sau cookie-uri.

## Documentație

[Harta proiectului](docs/README.md) · [Arhitectura](docs/arhitectura/prezentare.md) · [Fluxul de date](docs/arhitectura/flux-date.md) · [Metoda de predicție](docs/model/metoda-de-predictie.md) · [API](docs/arhitectura/api.md) · [Ghidul de rulare](docs/ghiduri/rulare.md) · [Note pentru licență](docs/licenta/note-licenta.md) · [Raportul de implementare](docs/istoric/raport-implementare.md)

## Limite

Aplicația este un proiect local de cercetare, nu un serviciu public. Datele istorice conțin corecții finale și liste de participanți reconstruite. Modelul de cursă nu învață din antrenamente, vreme, telemetrie, strategie sau dezvoltarea mașinilor. Scenariile și simularea campionatului se bazează pe ipoteze documentate. O probabilitate nu este o garanție.
