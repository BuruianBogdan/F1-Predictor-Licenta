# Harta proiectului

Pornește de aici când vrei să găsești ceva în cod sau în documentație.

## Unde caut în cod

| Vreau să văd sau să schimb… | Deschid |
|---|---|
| Ce informații primește modelul despre un pilot | `backend-python/ml/feature_engineering.py` |
| Modelele: regresie logistică, XGBoost, rețea neuronală | `backend-python/ml/race_model.py` |
| Formula simplă folosită ca reper | `backend-python/ml/baseline.py` |
| Antrenarea și modelul folosit în aplicație | `backend-python/ml/training.py` |
| Măsurarea acurateței pe versiuni | `scripts/models/evaluate_version.py` |
| Cum se construiește predicția afișată | `backend-python/services/predictions/prediction_service.py` |
| Simularea campionatului | `backend-python/services/predictions/championship_service.py` |
| Predicția actualizată în weekend | `backend-python/services/predictions/weekend_forecast_service.py` |
| Colectarea știrilor cu Selenium | `backend-python/data_sources/news_provider.py` |
| Efectul știrilor asupra predicției | `backend-python/services/news/news_impact_service.py` |
| Descărcarea rezultatelor oficiale | `backend-python/data_sources/jolpica_provider.py` |
| Adresele API-ului | `backend-python/api` |
| Paginile și stilurile interfeței | `frontend-java/src/main/resources` |

## Structura codului

```text
backend-python/
  app.py, config.py       pornirea și configurarea API-ului
  api/                    adresele HTTP; fără logică de calcul
  data_sources/           descărcarea datelor din surse externe
    timing/               date de cronometrare și telemetrie
  database/, models/      baza de date și tabelele ei
  repositories/           citirea și scrierea datelor de bază
  ml/                     informații, modele, antrenare
  services/
    catalog/              piloți, echipe, circuite, curse, clasamente
    sync/                 import, calitatea datelor, export, sarcini
    predictions/          cursă, campionat, weekend, scenarii, istoric
    race_control/         reluări, strategie, estimări în timpul cursei
    news/                 știri, efectul lor, explicații
    odds/                 cote de pariuri
  tests/                  teste, grupate la fel ca serviciile
scripts/
  data/                   sincronizare, migrare, copie de siguranță
  models/                 antrenare, evaluare, comparații
  verification/           verificări ale aplicației pornite
  tests/                  teste JavaScript pentru Race Control
frontend-java/            interfața Spring Boot
database/                 baza locală; nu este inclusă în Git
```

Regula: numele fișierelor de cod sunt în engleză, ca restul codului. Documentele au nume în română.

## Documentație

- **Ghiduri:** [pornire și depanare](ghiduri/rulare.md), [testare](ghiduri/testare.md), [actualizarea weekendului](ghiduri/actualizare-weekend.md), [actualizarea sesiunilor](ghiduri/actualizare-sesiuni.md), [diagnostic live](ghiduri/diagnostic-live.md)
- **Arhitectură:** [prezentare](arhitectura/prezentare.md), [API](arhitectura/api.md), [fluxul de date](arhitectura/flux-date.md), [resursele interfeței](arhitectura/resurse-interfata.md)
- **Model:** [metoda de predicție](model/metoda-de-predictie.md), [fișa modelului](model/fisa-modelului.md), [limitări](model/limitari.md)
- **Evaluare:** [raportul versiunilor](evaluare/raport-versiuni.md), cu câte un folder pentru fiecare versiune
- **Integrări:** [știri](integrari/stiri.md), [cote și Selenium](integrari/cote-si-selenium.md), [explicații LLM](integrari/explicatii-llm.md)
- **Race Control:** [prezentare](race-control/prezentare.md), [strategia cursei](race-control/strategie-cursa.md), [estimarea rezultatului](race-control/estimare-rezultat/model.md)
- **Licență:** [note pentru lucrare](licenta/note-licenta.md)

Folderele `istoric` și `verificari` conțin rapoarte și rezultate mai vechi. Sunt păstrate ca dovezi și pot menționa căi dinaintea reorganizării.
