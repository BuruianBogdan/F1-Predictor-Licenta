# Rezultate măsurate: V1

Test cronologic pe sezoanele 2022–2025, 92 curse. Fișier generat de `scripts/models/evaluate_version.py`.

## Înainte de weekend

| Ce măsurăm | Formulă simplă | Regresie logistică | Gradient boosting |
|---|---:|---:|---:|
| Câștigător ghicit | 45,7% | 50,0% | 53,3% |
| Câștigătorul e în primii 3 preziși | 72,8% | 79,3% | 73,9% |
| Piloți de podium ghiciți | 53,3% | 57,2% | 55,8% |
| Piloți din top 10 ghiciți | 74,2% | 75,1% | 73,9% |
| Poziție exactă ghicită | 11,6% | 11,9% | 13,1% |
| Eroare medie de poziție (locuri) | 3,894 | 3,900 | 4,023 |
| Penalizare probabilitate (log loss) | 1,686 | 1,648 | 1,863 |

**Câștigător ghicit, pe sezoane**

| Sezon | Formulă simplă | Regresie logistică | Gradient boosting |
|---|---:|---:|---:|
| 2022 | 40,9% | 59,1% | 59,1% |
| 2023 | 90,9% | 86,4% | 81,8% |
| 2024 | 25,0% | 37,5% | 41,7% |
| 2025 | 29,2% | 20,8% | 33,3% |

**Interval de încredere 95% pentru câștigător ghicit**

- Formulă simplă: 35,9% – 55,4%
- Regresie logistică: 40,2% – 59,8%
- Gradient boosting: 43,5% – 63,0%

## După calificări

| Ce măsurăm | Formulă simplă | Regresie logistică | Gradient boosting |
|---|---:|---:|---:|
| Câștigător ghicit | 53,3% | 53,3% | 57,6% |
| Câștigătorul e în primii 3 preziși | 81,5% | 85,9% | 88,0% |
| Piloți de podium ghiciți | 60,5% | 65,9% | 62,3% |
| Piloți din top 10 ghiciți | 77,0% | 78,7% | 77,0% |
| Poziție exactă ghicită | 13,4% | 13,8% | 13,2% |
| Eroare medie de poziție (locuri) | 3,551 | 3,273 | 3,614 |
| Penalizare probabilitate (log loss) | 1,440 | 1,312 | 1,388 |

**Câștigător ghicit, pe sezoane**

| Sezon | Formulă simplă | Regresie logistică | Gradient boosting |
|---|---:|---:|---:|
| 2022 | 40,9% | 50,0% | 45,5% |
| 2023 | 90,9% | 86,4% | 81,8% |
| 2024 | 45,8% | 41,7% | 50,0% |
| 2025 | 37,5% | 37,5% | 54,2% |

**Interval de încredere 95% pentru câștigător ghicit**

- Formulă simplă: 42,4% – 63,0%
- Regresie logistică: 43,5% – 63,0%
- Gradient boosting: 47,8% – 67,4%
