# Rezultate măsurate: V2

Test cronologic pe sezoanele 2022–2025, 92 curse. Fișier generat de `scripts/models/evaluate_version.py`.

## Înainte de weekend

| Ce măsurăm | Formulă simplă | Regresie logistică | Gradient boosting |
|---|---:|---:|---:|
| Câștigător ghicit | 46,7% | 47,8% | 52,2% |
| Câștigătorul e în primii 3 preziși | 72,8% | 78,3% | 75,0% |
| Piloți de podium ghiciți | 53,6% | 55,8% | 56,9% |
| Piloți din top 10 ghiciți | 74,2% | 74,9% | 74,9% |
| Poziție exactă ghicită | 11,8% | 11,9% | 13,6% |
| Eroare medie de poziție (locuri) | 3,889 | 3,776 | 3,930 |
| Penalizare probabilitate (log loss) | 1,690 | 1,641 | 1,869 |

**Câștigător ghicit, pe sezoane**

| Sezon | Formulă simplă | Regresie logistică | Gradient boosting |
|---|---:|---:|---:|
| 2022 | 40,9% | 59,1% | 59,1% |
| 2023 | 90,9% | 86,4% | 81,8% |
| 2024 | 29,2% | 29,2% | 41,7% |
| 2025 | 29,2% | 20,8% | 29,2% |

**Interval de încredere 95% pentru câștigător ghicit**

- Formulă simplă: 37,0% – 57,6%
- Regresie logistică: 38,0% – 57,6%
- Gradient boosting: 42,4% – 62,0%

## După calificări

| Ce măsurăm | Formulă simplă | Regresie logistică | Gradient boosting |
|---|---:|---:|---:|
| Câștigător ghicit | 53,3% | 52,2% | 56,5% |
| Câștigătorul e în primii 3 preziși | 81,5% | 84,8% | 88,0% |
| Piloți de podium ghiciți | 60,5% | 66,3% | 62,3% |
| Piloți din top 10 ghiciți | 77,2% | 79,2% | 77,6% |
| Poziție exactă ghicită | 13,5% | 14,6% | 12,9% |
| Eroare medie de poziție (locuri) | 3,551 | 3,250 | 3,582 |
| Penalizare probabilitate (log loss) | 1,442 | 1,318 | 1,389 |

**Câștigător ghicit, pe sezoane**

| Sezon | Formulă simplă | Regresie logistică | Gradient boosting |
|---|---:|---:|---:|
| 2022 | 40,9% | 50,0% | 45,5% |
| 2023 | 90,9% | 86,4% | 81,8% |
| 2024 | 45,8% | 41,7% | 50,0% |
| 2025 | 37,5% | 33,3% | 50,0% |

**Interval de încredere 95% pentru câștigător ghicit**

- Formulă simplă: 42,4% – 63,0%
- Regresie logistică: 42,4% – 62,0%
- Gradient boosting: 46,7% – 66,3%

## V2 față de V1

„Neconcludent” înseamnă că diferența poate fi doar întâmplare (intervalul de 95% include zero). Verdictele nu sunt corectate pentru numărul mare de comparații.

| Moment | Model | Ce măsurăm | Diferență | Interval 95% | Verdict |
|---|---|---|---:|---:|---|
| Înainte de weekend | Formulă simplă | Câștigător ghicit | +1,1 pp | +0,0 pp … +3,3 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Piloți de podium ghiciți | +0,4 pp | +0,0 pp … +1,1 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Piloți din top 10 ghiciți | +0,0 pp | -0,3 pp … +0,3 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Eroare medie de poziție (locuri) | -0,004 | -0,019 … +0,009 | neconcludent |
| Înainte de weekend | Regresie logistică | Câștigător ghicit | -2,2 pp | -5,4 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Regresie logistică | Câștigătorul e în primii 3 preziși | -1,1 pp | -5,4 pp … +3,3 pp | neconcludent |
| Înainte de weekend | Regresie logistică | Piloți de podium ghiciți | -1,4 pp | -3,3 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Regresie logistică | Piloți din top 10 ghiciți | -0,2 pp | -1,1 pp … +0,7 pp | neconcludent |
| Înainte de weekend | Regresie logistică | Eroare medie de poziție (locuri) | -0,124 | -0,209 … -0,041 | mai bine |
| Înainte de weekend | Gradient boosting | Câștigător ghicit | -1,1 pp | -5,4 pp … +2,2 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Câștigătorul e în primii 3 preziși | +1,1 pp | +0,0 pp … +3,3 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Piloți de podium ghiciți | +1,1 pp | -0,7 pp … +2,9 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Piloți din top 10 ghiciți | +1,0 pp | +0,1 pp … +1,8 pp | mai bine |
| Înainte de weekend | Gradient boosting | Eroare medie de poziție (locuri) | -0,093 | -0,141 … -0,050 | mai bine |
| După calificări | Formulă simplă | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Formulă simplă | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Formulă simplă | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Formulă simplă | Piloți din top 10 ghiciți | +0,2 pp | +0,0 pp … +0,5 pp | neconcludent |
| După calificări | Formulă simplă | Eroare medie de poziție (locuri) | -0,000 | -0,013 … +0,013 | neconcludent |
| După calificări | Regresie logistică | Câștigător ghicit | -1,1 pp | -3,3 pp … +0,0 pp | neconcludent |
| După calificări | Regresie logistică | Câștigătorul e în primii 3 preziși | -1,1 pp | -3,3 pp … +0,0 pp | neconcludent |
| După calificări | Regresie logistică | Piloți de podium ghiciți | +0,4 pp | +0,0 pp … +1,1 pp | neconcludent |
| După calificări | Regresie logistică | Piloți din top 10 ghiciți | +0,5 pp | -0,2 pp … +1,4 pp | neconcludent |
| După calificări | Regresie logistică | Eroare medie de poziție (locuri) | -0,023 | -0,061 … +0,017 | neconcludent |
| După calificări | Gradient boosting | Câștigător ghicit | -1,1 pp | -3,3 pp … +0,0 pp | neconcludent |
| După calificări | Gradient boosting | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Gradient boosting | Piloți de podium ghiciți | +0,0 pp | -1,1 pp … +1,1 pp | neconcludent |
| După calificări | Gradient boosting | Piloți din top 10 ghiciți | +0,7 pp | -0,3 pp … +1,6 pp | neconcludent |
| După calificări | Gradient boosting | Eroare medie de poziție (locuri) | -0,032 | -0,063 … -0,000 | mai bine |
