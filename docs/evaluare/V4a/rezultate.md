# Rezultate măsurate: V4a

Test cronologic pe sezoanele 2022–2025, 92 curse. Fișier generat de `scripts/models/evaluate_version.py`.

## Înainte de weekend

| Ce măsurăm | Formulă simplă | Regresie logistică | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|---:|
| Câștigător ghicit | 46,7% | 47,8% | 52,2% | 51,1% | 51,1% |
| Câștigătorul e în primii 3 preziși | 72,8% | 78,3% | 75,0% | 78,3% | 77,2% |
| Piloți de podium ghiciți | 53,6% | 55,8% | 56,9% | 55,4% | 55,1% |
| Piloți din top 10 ghiciți | 74,2% | 74,9% | 74,9% | 75,2% | 75,4% |
| Poziție exactă ghicită | 11,8% | 11,9% | 13,6% | 11,6% | 10,9% |
| Eroare medie de poziție (locuri) | 3,889 | 3,776 | 3,930 | 3,946 | 3,794 |
| Penalizare probabilitate (log loss) | 1,690 | 1,641 | 1,869 | 1,743 | 1,598 |

**Câștigător ghicit, pe sezoane**

| Sezon | Formulă simplă | Regresie logistică | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|---:|
| 2022 | 40,9% | 59,1% | 59,1% | 63,6% | 59,1% |
| 2023 | 90,9% | 86,4% | 81,8% | 81,8% | 86,4% |
| 2024 | 29,2% | 29,2% | 41,7% | 37,5% | 29,2% |
| 2025 | 29,2% | 20,8% | 29,2% | 25,0% | 33,3% |

**Interval de încredere 95% pentru câștigător ghicit**

- Formulă simplă: 37,0% – 57,6%
- Regresie logistică: 38,0% – 57,6%
- Gradient boosting: 42,4% – 62,0%
- XGBoost: 41,3% – 60,9%
- Rețea neuronală: 41,3% – 60,9%

## După calificări

| Ce măsurăm | Formulă simplă | Regresie logistică | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|---:|
| Câștigător ghicit | 53,3% | 52,2% | 56,5% | 57,6% | 53,3% |
| Câștigătorul e în primii 3 preziși | 81,5% | 84,8% | 88,0% | 92,4% | 82,6% |
| Piloți de podium ghiciți | 60,5% | 66,3% | 62,3% | 65,2% | 62,3% |
| Piloți din top 10 ghiciți | 77,2% | 79,2% | 77,6% | 78,0% | 79,7% |
| Poziție exactă ghicită | 13,5% | 14,6% | 12,9% | 12,7% | 13,9% |
| Eroare medie de poziție (locuri) | 3,551 | 3,250 | 3,582 | 3,512 | 3,281 |
| Penalizare probabilitate (log loss) | 1,442 | 1,318 | 1,389 | 1,279 | 1,337 |

**Câștigător ghicit, pe sezoane**

| Sezon | Formulă simplă | Regresie logistică | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|---:|
| 2022 | 40,9% | 50,0% | 45,5% | 40,9% | 63,6% |
| 2023 | 90,9% | 86,4% | 81,8% | 86,4% | 81,8% |
| 2024 | 45,8% | 41,7% | 50,0% | 50,0% | 37,5% |
| 2025 | 37,5% | 33,3% | 50,0% | 54,2% | 33,3% |

**Interval de încredere 95% pentru câștigător ghicit**

- Formulă simplă: 42,4% – 63,0%
- Regresie logistică: 42,4% – 62,0%
- Gradient boosting: 46,7% – 66,3%
- XGBoost: 47,8% – 67,4%
- Rețea neuronală: 43,5% – 63,0%

## După publicarea grilei

| Ce măsurăm | Formulă simplă | Regresie logistică | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|---:|
| Câștigător ghicit | 53,3% | 51,1% | 57,6% | 57,6% | 53,3% |
| Câștigătorul e în primii 3 preziși | 82,6% | 83,7% | 88,0% | 90,2% | 84,8% |
| Piloți de podium ghiciți | 60,5% | 66,3% | 65,6% | 65,9% | 64,9% |
| Piloți din top 10 ghiciți | 77,3% | 79,1% | 78,3% | 78,7% | 79,2% |
| Poziție exactă ghicită | 13,9% | 14,9% | 13,9% | 13,8% | 13,5% |
| Eroare medie de poziție (locuri) | 3,541 | 3,240 | 3,489 | 3,481 | 3,262 |
| Penalizare probabilitate (log loss) | 1,459 | 1,339 | 1,380 | 1,286 | 1,315 |

**Câștigător ghicit, pe sezoane**

| Sezon | Formulă simplă | Regresie logistică | Gradient boosting | XGBoost | Rețea neuronală |
|---|---:|---:|---:|---:|---:|
| 2022 | 40,9% | 45,5% | 45,5% | 36,4% | 59,1% |
| 2023 | 90,9% | 90,9% | 77,3% | 81,8% | 86,4% |
| 2024 | 45,8% | 37,5% | 50,0% | 50,0% | 37,5% |
| 2025 | 37,5% | 33,3% | 58,3% | 62,5% | 33,3% |

**Interval de încredere 95% pentru câștigător ghicit**

- Formulă simplă: 42,4% – 63,0%
- Regresie logistică: 41,3% – 60,9%
- Gradient boosting: 47,8% – 67,4%
- XGBoost: 46,7% – 67,4%
- Rețea neuronală: 43,5% – 63,0%

## Ce aduce grila, față de predicția după calificări

„Neconcludent” înseamnă că diferența poate fi doar întâmplare (intervalul de 95% include zero). Verdictele nu sunt corectate pentru numărul mare de comparații.

| Moment | Model | Ce măsurăm | Diferență | Interval 95% | Verdict |
|---|---|---|---:|---:|---|
| După publicarea grilei | Formulă simplă | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Câștigătorul e în primii 3 preziși | +1,1 pp | +0,0 pp … +3,3 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Piloți de podium ghiciți | +0,0 pp | -1,4 pp … +1,4 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Piloți din top 10 ghiciți | +0,1 pp | -0,4 pp … +0,7 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Eroare medie de poziție (locuri) | -0,010 | -0,036 … +0,017 | neconcludent |
| După publicarea grilei | Regresie logistică | Câștigător ghicit | -1,1 pp | -5,4 pp … +2,2 pp | neconcludent |
| După publicarea grilei | Regresie logistică | Câștigătorul e în primii 3 preziși | -1,1 pp | -5,4 pp … +3,3 pp | neconcludent |
| După publicarea grilei | Regresie logistică | Piloți de podium ghiciți | +0,0 pp | -2,2 pp … +2,2 pp | neconcludent |
| După publicarea grilei | Regresie logistică | Piloți din top 10 ghiciți | -0,1 pp | -0,7 pp … +0,4 pp | neconcludent |
| După publicarea grilei | Regresie logistică | Eroare medie de poziție (locuri) | -0,010 | -0,052 … +0,034 | neconcludent |
| După publicarea grilei | Gradient boosting | Câștigător ghicit | +1,1 pp | -4,3 pp … +6,5 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Câștigătorul e în primii 3 preziși | +0,0 pp | -5,4 pp … +5,4 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Piloți de podium ghiciți | +3,3 pp | +0,7 pp … +6,2 pp | mai bine |
| După publicarea grilei | Gradient boosting | Piloți din top 10 ghiciți | +0,7 pp | -0,5 pp … +1,8 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Eroare medie de poziție (locuri) | -0,094 | -0,153 … -0,037 | mai bine |
| După publicarea grilei | XGBoost | Câștigător ghicit | +0,0 pp | -5,4 pp … +5,4 pp | neconcludent |
| După publicarea grilei | XGBoost | Câștigătorul e în primii 3 preziși | -2,2 pp | -5,4 pp … +0,0 pp | neconcludent |
| După publicarea grilei | XGBoost | Piloți de podium ghiciți | +0,7 pp | -1,4 pp … +2,9 pp | neconcludent |
| După publicarea grilei | XGBoost | Piloți din top 10 ghiciți | +0,7 pp | -0,2 pp … +1,5 pp | neconcludent |
| După publicarea grilei | XGBoost | Eroare medie de poziție (locuri) | -0,031 | -0,090 … +0,030 | neconcludent |
| După publicarea grilei | Rețea neuronală | Câștigător ghicit | +0,0 pp | -6,5 pp … +6,5 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Câștigătorul e în primii 3 preziși | +2,2 pp | +0,0 pp … +5,4 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Piloți de podium ghiciți | +2,5 pp | +0,0 pp … +5,1 pp | mai bine |
| După publicarea grilei | Rețea neuronală | Piloți din top 10 ghiciți | -0,4 pp | -1,3 pp … +0,3 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Eroare medie de poziție (locuri) | -0,020 | -0,077 … +0,040 | neconcludent |

## Ce aduce grila, numai în cele 33 curse cu penalizări mari sau start de la boxe

„Neconcludent” înseamnă că diferența poate fi doar întâmplare (intervalul de 95% include zero). Verdictele nu sunt corectate pentru numărul mare de comparații.

| Moment | Model | Ce măsurăm | Diferență | Interval 95% | Verdict |
|---|---|---|---:|---:|---|
| După publicarea grilei | Formulă simplă | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Câștigătorul e în primii 3 preziși | +3,0 pp | +0,0 pp … +9,1 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Piloți de podium ghiciți | +1,0 pp | -2,0 pp … +5,1 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Piloți din top 10 ghiciți | +0,9 pp | -0,3 pp … +2,1 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Eroare medie de poziție (locuri) | -0,003 | -0,064 … +0,061 | neconcludent |
| După publicarea grilei | Regresie logistică | Câștigător ghicit | +0,0 pp | -9,1 pp … +9,1 pp | neconcludent |
| După publicarea grilei | Regresie logistică | Câștigătorul e în primii 3 preziși | -3,0 pp | -12,1 pp … +6,1 pp | neconcludent |
| După publicarea grilei | Regresie logistică | Piloți de podium ghiciți | +1,0 pp | -3,0 pp … +5,1 pp | neconcludent |
| După publicarea grilei | Regresie logistică | Piloți din top 10 ghiciți | +0,0 pp | -1,2 pp … +1,2 pp | neconcludent |
| După publicarea grilei | Regresie logistică | Eroare medie de poziție (locuri) | -0,021 | -0,121 … +0,079 | neconcludent |
| După publicarea grilei | Gradient boosting | Câștigător ghicit | +0,0 pp | -12,1 pp … +12,1 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Câștigătorul e în primii 3 preziși | -3,0 pp | -15,2 pp … +6,1 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Piloți de podium ghiciți | +1,0 pp | -4,0 pp … +6,1 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Piloți din top 10 ghiciți | +0,6 pp | -1,5 pp … +2,7 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Eroare medie de poziție (locuri) | -0,070 | -0,176 … +0,027 | neconcludent |
| După publicarea grilei | XGBoost | Câștigător ghicit | -3,0 pp | -12,1 pp … +6,1 pp | neconcludent |
| După publicarea grilei | XGBoost | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După publicarea grilei | XGBoost | Piloți de podium ghiciți | +3,0 pp | -2,0 pp … +8,1 pp | neconcludent |
| După publicarea grilei | XGBoost | Piloți din top 10 ghiciți | +0,6 pp | -0,9 pp … +2,1 pp | neconcludent |
| După publicarea grilei | XGBoost | Eroare medie de poziție (locuri) | -0,058 | -0,155 … +0,042 | neconcludent |
| După publicarea grilei | Rețea neuronală | Câștigător ghicit | +0,0 pp | -9,1 pp … +9,1 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Câștigătorul e în primii 3 preziși | +3,0 pp | +0,0 pp … +9,1 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Piloți de podium ghiciți | +0,0 pp | -5,1 pp … +5,1 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Piloți din top 10 ghiciți | +0,0 pp | -1,8 pp … +1,5 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Eroare medie de poziție (locuri) | -0,012 | -0,142 … +0,124 | neconcludent |

## Fiecare model față de regresie logistică (modelul din aplicație)

„Neconcludent” înseamnă că diferența poate fi doar întâmplare (intervalul de 95% include zero). Verdictele nu sunt corectate pentru numărul mare de comparații.

| Moment | Model | Ce măsurăm | Diferență | Interval 95% | Verdict |
|---|---|---|---:|---:|---|
| Înainte de weekend | Formulă simplă | Câștigător ghicit | -1,1 pp | -12,0 pp … +9,8 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Câștigătorul e în primii 3 preziși | -5,4 pp | -15,2 pp … +3,3 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Piloți de podium ghiciți | -2,2 pp | -7,2 pp … +2,5 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Piloți din top 10 ghiciți | -0,7 pp | -2,1 pp … +0,7 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Eroare medie de poziție (locuri) | +0,113 | -0,015 … +0,242 | neconcludent |
| După calificări | Formulă simplă | Câștigător ghicit | +1,1 pp | -8,7 pp … +10,9 pp | neconcludent |
| După calificări | Formulă simplă | Câștigătorul e în primii 3 preziși | -3,3 pp | -12,0 pp … +5,4 pp | neconcludent |
| După calificări | Formulă simplă | Piloți de podium ghiciți | -5,8 pp | -10,5 pp … -0,7 pp | mai slab |
| După calificări | Formulă simplă | Piloți din top 10 ghiciți | -2,1 pp | -3,5 pp … -0,7 pp | mai slab |
| După calificări | Formulă simplă | Eroare medie de poziție (locuri) | +0,301 | +0,191 … +0,406 | mai slab |
| După publicarea grilei | Formulă simplă | Câștigător ghicit | +2,2 pp | -7,6 pp … +12,0 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Câștigătorul e în primii 3 preziși | -1,1 pp | -9,8 pp … +7,6 pp | neconcludent |
| După publicarea grilei | Formulă simplă | Piloți de podium ghiciți | -5,8 pp | -10,5 pp … -1,1 pp | mai slab |
| După publicarea grilei | Formulă simplă | Piloți din top 10 ghiciți | -1,8 pp | -3,3 pp … -0,3 pp | mai slab |
| După publicarea grilei | Formulă simplă | Eroare medie de poziție (locuri) | +0,301 | +0,183 … +0,413 | mai slab |
| Înainte de weekend | Gradient boosting | Câștigător ghicit | +4,3 pp | -3,3 pp … +12,0 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Câștigătorul e în primii 3 preziși | -3,3 pp | -9,8 pp … +3,3 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Piloți de podium ghiciți | +1,1 pp | -3,3 pp … +5,1 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Piloți din top 10 ghiciți | -0,0 pp | -1,2 pp … +1,3 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Eroare medie de poziție (locuri) | +0,154 | +0,021 … +0,282 | mai slab |
| După calificări | Gradient boosting | Câștigător ghicit | +4,3 pp | -4,3 pp … +13,0 pp | neconcludent |
| După calificări | Gradient boosting | Câștigătorul e în primii 3 preziși | +3,3 pp | -3,3 pp … +9,8 pp | neconcludent |
| După calificări | Gradient boosting | Piloți de podium ghiciți | -4,0 pp | -7,6 pp … -0,4 pp | mai slab |
| După calificări | Gradient boosting | Piloți din top 10 ghiciți | -1,6 pp | -3,0 pp … -0,3 pp | mai slab |
| După calificări | Gradient boosting | Eroare medie de poziție (locuri) | +0,332 | +0,226 … +0,439 | mai slab |
| După publicarea grilei | Gradient boosting | Câștigător ghicit | +6,5 pp | -2,2 pp … +15,2 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Câștigătorul e în primii 3 preziși | +4,3 pp | -2,2 pp … +10,9 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Piloți de podium ghiciți | -0,7 pp | -4,3 pp … +3,3 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Piloți din top 10 ghiciți | -0,9 pp | -2,1 pp … +0,4 pp | neconcludent |
| După publicarea grilei | Gradient boosting | Eroare medie de poziție (locuri) | +0,248 | +0,147 … +0,352 | mai slab |
| Înainte de weekend | XGBoost | Câștigător ghicit | +3,3 pp | -1,1 pp … +8,7 pp | neconcludent |
| Înainte de weekend | XGBoost | Câștigătorul e în primii 3 preziși | +0,0 pp | -5,4 pp … +5,4 pp | neconcludent |
| Înainte de weekend | XGBoost | Piloți de podium ghiciți | -0,4 pp | -4,0 pp … +3,3 pp | neconcludent |
| Înainte de weekend | XGBoost | Piloți din top 10 ghiciți | +0,3 pp | -0,8 pp … +1,4 pp | neconcludent |
| Înainte de weekend | XGBoost | Eroare medie de poziție (locuri) | +0,170 | +0,053 … +0,288 | mai slab |
| După calificări | XGBoost | Câștigător ghicit | +5,4 pp | -2,2 pp … +13,0 pp | neconcludent |
| După calificări | XGBoost | Câștigătorul e în primii 3 preziși | +7,6 pp | +2,2 pp … +14,1 pp | mai bine |
| După calificări | XGBoost | Piloți de podium ghiciți | -1,1 pp | -4,7 pp … +2,5 pp | neconcludent |
| După calificări | XGBoost | Piloți din top 10 ghiciți | -1,2 pp | -2,2 pp … -0,2 pp | mai slab |
| După calificări | XGBoost | Eroare medie de poziție (locuri) | +0,262 | +0,158 … +0,369 | mai slab |
| După publicarea grilei | XGBoost | Câștigător ghicit | +6,5 pp | -2,2 pp … +15,2 pp | neconcludent |
| După publicarea grilei | XGBoost | Câștigătorul e în primii 3 preziși | +6,5 pp | +0,0 pp … +13,0 pp | neconcludent |
| După publicarea grilei | XGBoost | Piloți de podium ghiciți | -0,4 pp | -4,0 pp … +3,3 pp | neconcludent |
| După publicarea grilei | XGBoost | Piloți din top 10 ghiciți | -0,4 pp | -1,6 pp … +0,8 pp | neconcludent |
| După publicarea grilei | XGBoost | Eroare medie de poziție (locuri) | +0,241 | +0,139 … +0,341 | mai slab |
| Înainte de weekend | Rețea neuronală | Câștigător ghicit | +3,3 pp | +0,0 pp … +7,6 pp | neconcludent |
| Înainte de weekend | Rețea neuronală | Câștigătorul e în primii 3 preziși | -1,1 pp | -5,4 pp … +3,3 pp | neconcludent |
| Înainte de weekend | Rețea neuronală | Piloți de podium ghiciți | -0,7 pp | -4,0 pp … +2,5 pp | neconcludent |
| Înainte de weekend | Rețea neuronală | Piloți din top 10 ghiciți | +0,5 pp | -0,2 pp … +1,4 pp | neconcludent |
| Înainte de weekend | Rețea neuronală | Eroare medie de poziție (locuri) | +0,018 | -0,041 … +0,076 | neconcludent |
| După calificări | Rețea neuronală | Câștigător ghicit | +1,1 pp | -6,5 pp … +8,7 pp | neconcludent |
| După calificări | Rețea neuronală | Câștigătorul e în primii 3 preziși | -2,2 pp | -6,5 pp … +2,2 pp | neconcludent |
| După calificări | Rețea neuronală | Piloți de podium ghiciți | -4,0 pp | -6,9 pp … -1,1 pp | mai slab |
| După calificări | Rețea neuronală | Piloți din top 10 ghiciți | +0,4 pp | -0,5 pp … +1,4 pp | neconcludent |
| După calificări | Rețea neuronală | Eroare medie de poziție (locuri) | +0,031 | -0,014 … +0,077 | neconcludent |
| După publicarea grilei | Rețea neuronală | Câștigător ghicit | +2,2 pp | -4,3 pp … +8,7 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Câștigătorul e în primii 3 preziși | +1,1 pp | -4,3 pp … +6,5 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Piloți de podium ghiciți | -1,4 pp | -4,3 pp … +1,4 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Piloți din top 10 ghiciți | +0,1 pp | -1,1 pp … +1,3 pp | neconcludent |
| După publicarea grilei | Rețea neuronală | Eroare medie de poziție (locuri) | +0,022 | -0,018 … +0,061 | neconcludent |

## V4a față de V3

„Neconcludent” înseamnă că diferența poate fi doar întâmplare (intervalul de 95% include zero). Verdictele nu sunt corectate pentru numărul mare de comparații.

| Moment | Model | Ce măsurăm | Diferență | Interval 95% | Verdict |
|---|---|---|---:|---:|---|
| Înainte de weekend | Formulă simplă | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Formulă simplă | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| Înainte de weekend | Regresie logistică | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Regresie logistică | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Regresie logistică | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Regresie logistică | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Regresie logistică | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| Înainte de weekend | Gradient boosting | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Gradient boosting | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| Înainte de weekend | XGBoost | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | XGBoost | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | XGBoost | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | XGBoost | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | XGBoost | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| Înainte de weekend | Rețea neuronală | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Rețea neuronală | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Rețea neuronală | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Rețea neuronală | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| Înainte de weekend | Rețea neuronală | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| După calificări | Formulă simplă | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Formulă simplă | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Formulă simplă | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Formulă simplă | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Formulă simplă | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| După calificări | Regresie logistică | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Regresie logistică | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Regresie logistică | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Regresie logistică | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Regresie logistică | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| După calificări | Gradient boosting | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Gradient boosting | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Gradient boosting | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Gradient boosting | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Gradient boosting | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| După calificări | XGBoost | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | XGBoost | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | XGBoost | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | XGBoost | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | XGBoost | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
| După calificări | Rețea neuronală | Câștigător ghicit | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Rețea neuronală | Câștigătorul e în primii 3 preziși | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Rețea neuronală | Piloți de podium ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Rețea neuronală | Piloți din top 10 ghiciți | +0,0 pp | +0,0 pp … +0,0 pp | neconcludent |
| După calificări | Rețea neuronală | Eroare medie de poziție (locuri) | +0,000 | +0,000 … +0,000 | neconcludent |
