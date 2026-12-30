# Live outcome historical evaluation

Measured on 2026-10-14T20:24:07.782315+00:00. Model `race-outcome-v1`, 1,800 draws, seed 42. Calibration **NOT_VALIDATED**. No test-set tuning or calibration fitting.

## Design

Fraction of actual elapsed race time from observed Session Started to chequered flag (terminal Session Finished fallback); race end chooses evaluation instants only, never a predictor.

Training hazard: verified GP seasons 2019–2023 (104 races, 2,072 starters, 113,344 completed car-laps). Evaluation: eleven independent session identities in 2024 and 2026, at 10/25/50/75/90% elapsed race time. There are 55 requested cutoffs, 49 complete experimental estimates and six INSUFFICIENT_DATA cutoffs. No unsupported cutoff is silently dropped from coverage. The 49 estimates include 1,006 driver-market labels for Win/Podium/Top10 and 1,001 known awarded-points labels. Five missing official points labels are excluded only from points metrics, not replaced with zero.

| Session key | Season | Session / circuit | Available / 5 |
|---|---:|---|---:|
| 9506 | 2024 | Sprint / Miami | 3 |
| 9523 | 2024 | Race / Monte Carlo | 3 |
| 9531 | 2024 | Race / Montreal | 5 |
| 9558 | 2024 | Race / Silverstone | 5 |
| 9574 | 2024 | Race / Spa-Francorchamps | 5 |
| 9636 | 2024 | Race / Interlagos | 5 |
| 9644 | 2024 | Race / Las Vegas | 5 |
| 9662 | 2024 | Race / Yas Marina Circuit | 5 |
| 11731 | 2026 | Race / Kuala Lumpur | 5 |
| 11383 | 2026 | Sprint / Singapore | 3 |
| 11388 | 2026 | Race / Singapore | 5 |

Monaco, Montreal, Silverstone, Spa, Interlagos and Las Vegas extend the previous four-session set; Miami and Singapore supply Sprint races. Observed rain, SC/VSC and retirements occur in these archives. These are selected available races, not a representative random population. Final published results are labels only, including later corrected Spa disqualification. The actual finish time is used solely to select evaluation instants. Original publication latency is not reconstructed.

## Aggregate metrics

| Method | Full-field Win cutoffs | Top-1 | Top-3 coverage | Multiclass Brier | Log loss |
|---|---:|---:|---:|---:|---:|
| current_order | 55 | 74.5% | 74.5% | 0.5091 | 7.0334 |
| current_leader | 55 | 74.5% | 74.5% | 0.5091 | 7.0334 |
| race_outcome_v1 | 49 | 59.2% | 93.9% | 0.6536 | 1.4189 |
| clean_pace_order | 51 | 41.2% | 41.2% | 1.1765 | 16.2535 |
| strategy_v1 | 33 | 51.5% | 81.8% | 0.7131 | 3.1457 |

These rows have different coverage and must not be read as an uncontrolled head-to-head ranking. Deterministic order/leader/pace predictions become one-hot probabilities; they are not calibrated probability models. Zero-probability ties do not count as Top-3 picks. Multiclass Brier includes the explicit no-classified-winner category (observed target zero in these completed evaluation races). Log loss uses a 1e-12 numerical floor.

| New-model market | Labels | Brier | Binary log loss | 10-bin ECE | ROC-AUC | Average precision | FP / FN at .5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| win_probability | 1006 | 0.0318 | 0.1100 | 0.0111 | 0.9516 | 0.5447 | 12 / 31 |
| podium_probability | 1006 | 0.0741 | 0.2654 | 0.0449 | 0.9294 | 0.6896 | 43 / 59 |
| top10_probability | 1006 | 0.1211 | 0.4100 | 0.0433 | 0.9086 | 0.8858 | 102 / 66 |
| points_probability | 1001 | 0.1196 | 0.4035 | 0.0466 | 0.9123 | 0.8894 | 99 / 66 |

ROC-AUC and average precision are descriptive ranking statistics because both classes are present, not evidence of independent sample size or calibrated odds. Driver labels within a race and its five cutoffs are strongly correlated. No confidence interval based on an independent Bernoulli sample is claimed. PR-AUC here means sklearn average precision, not trapezoidal PR integration.

## Matched comparisons

| Comparator | Common full-field cutoffs | New Top-1 | Comparator Top-1 | New Win Brier | Comparator Win Brier |
|---|---:|---:|---:|---:|---:|
| current_order | 49 | 59.2% | 71.4% | 0.6536 | 0.5714 |
| current_leader | 49 | 59.2% | 71.4% | 0.6536 | 0.5714 |
| clean_pace_order | 49 | 59.2% | 38.8% | 0.6536 | 1.2245 |
| strategy_v1 | 31 | 61.3% | 54.8% | 0.6584 | 0.6960 |

On all 49 common leader/order cuts, the new model is **worse at winner Top-1 and winner Brier**. On 31 cuts shared with full-field strategy v1, new Top-1 is 61.3% versus 54.8%; that small descriptive advantage does not prove generalization. The earlier published four-session benchmark remains intact, not overwritten. Shared TRACK CLEAR normalization is corrected for both current implementations; the strategy equations themselves are retained.

| Matched current-order binary market | Labels | New Brier | Order Brier |
|---|---:|---:|---:|
| win_probability | 1006 | 0.0318 | 0.0278 |
| podium_probability | 1006 | 0.0741 | 0.0636 |
| top10_probability | 1006 | 0.1211 | 0.1412 |
| points_probability | 1001 | 0.1196 | 0.1339 |

Top10 and Points Brier improve against current order on these labels, whereas Win and Podium do not. No deployment switch or hyperparameter choice was made from the test scores. The current-order view remains visible in the existing timing tower.

## Progress-specific new-model metrics

| Elapsed progress | Valid cuts | Win Top-1 | Win Top-3 | Win multiclass Brier | Win log loss | Top10 Brier | Points Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| 10% | 8 | 50.0% | 100.0% | 0.6873 | 1.4125 | 0.1818 | 0.1825 |
| 25% | 8 | 50.0% | 87.5% | 0.8034 | 1.8493 | 0.1715 | 0.1724 |
| 50% | 11 | 45.5% | 81.8% | 0.8780 | 2.1220 | 0.1238 | 0.1217 |
| 75% | 11 | 63.6% | 100.0% | 0.5952 | 1.1138 | 0.0872 | 0.0860 |
| 90% | 11 | 81.8% | 100.0% | 0.3542 | 0.7126 | 0.0714 | 0.0674 |

## Reliability and error analysis

![Raw reliability with per-bin counts](../../evaluare/rapoarte-initiale/live-outcome-reliability.png)

Winner top-label ECE is 0.2252; binary Win ECE is a different statistic dominated by many low-probability non-winners. The plot reports raw bin means and empirical event frequencies, with observation counts. Small tail bins and within-race correlation make apparent closeness to the diagonal insufficient for calibration claims. No temperature/isotonic fitting was applied; a separate larger race-level calibration set is required.

The weaker winner result is consistent with current limitations: extrapolated compound/stint pace, uncertain fuel and traffic, heuristic mandatory stops, pooled independent retirement hazard and missing prospective weather/flags. V1 additionally dropped missing-gap candidates and normalized a subset, making its Top10 extension invalid. The new model addresses field consistency rather than assuming simulation complexity must beat a leader baseline. Attribution of performance changes to individual components requires a separate pre-specified ablation study; it is not inferred from this test set.

Two early cuts in each Sprint and two early Monaco cuts lack sufficient clean pace/coverage. They return null probabilities. The source TRACK CLEAR bug originally suppressed later Sprint/Abu Dhabi pace; it was fixed from observed message semantics, not selected to optimize test scores. Source archive windows originally extended past the chequered flag; cuts now span actual race time, not the scheduled two-hour archive tail.

## Reproduction and evidence

```sh
backend-python/.venv/bin/python scripts/models/backtest_live_outcomes.py
backend-python/.venv/bin/python scripts/models/plot_live_outcome_evaluation.py
backend-python/.venv/bin/python scripts/verification/verify_live_outcome_performance.py
```

The evaluator uses existing local archives first, then timing-only evaluation cache. `--keys <comma-list>` selects sessions. `--download` is explicit and uses existing bounded requests/retries with pauses; no uncontrolled batch requests run during standard evaluation. Results, per-driver predictions/targets, cutoffs, coverage, matched comparisons, per-progress metrics and hazard provenance are in [LIVE_OUTCOME_BACKTEST.json](../../evaluare/rapoarte-initiale/live-outcome-backtest.json). Missing historical pre-race ranking priors are not retrospectively created.

Proper scoring rules and reliability have distinct roles; see [Gneiting & Raftery (2007)](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf). See [limitations](limitari.md) for live acceptance and unmodelled race adjudication.
