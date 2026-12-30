# Outcome pipeline repair and verification

## Existing local engine preserved

The three local `live_outcome_*.py` files were already newer than remote HEAD `53f611e`. Their content hashes remain unchanged by this repair. There is one full-field model, `race-outcome-v1`, with default 1,800 Monte Carlo draws, seed 42, and explicit experimental/NOT_VALIDATED labelling. No replacement model or hardcoded probabilities was added.

The pipeline is: cursor-filtered Race Control frame → feature builder → full-field simulation → aggregate cache/worker → Flask additive `outcome_probabilities` → Spring proxy → `RaceControlOutcomes.Board`. A single bounded worker and shared fingerprinted cache avoid computation on every map frame. Paused COMPUTING frames continue polling. Live stale-source rules prevent a new apparently fresh forecast; earlier same-context values may only remain as labelled STALE_INPUTS.

## Why the user saw no predictions

Future Mexico FP1 must remain disconnected. FP/Q/SQ legitimately return NOT_A_RACE, but the old UI displayed a full table of nulls and a generic waiting explanation. Session selection now initializes WAITING_FOR_START for race sessions or compact NOT_A_RACE guidance for non-races, with Race/Sprint shortcuts. A prepare/catalog failure becomes ERROR. Missing optional outcome output clears old results. The duplicated strategy explanation below is rendered once.

GP/Sprint retain the upper full-field table with Win, Podium, Top10, Points, expected position and Win trend, selected-driver highlighting, team colours, sort/filter and mobile expansion. The worker's PARTIAL_INPUTS quality status is retained, together with an explicit experimental model label. EXPERIMENTAL is also accepted by the renderer as an estimate status. Existing model contracts remain additive and compatible.

## Genuine historical output

The real GP archive 11731 was evaluated at 10%, 25%, 50%, 75% and 90% elapsed time. All five cuts returned PARTIAL_INPUTS with 22 drivers and bounded monotone probabilities, through Flask and the Spring proxy. Full output, cutoff UTC and snapshot identity are retained in [browser evidence](../verificari/race-control-repair-browser.json). For example, VER's GP probabilities at the 50% cut (`2026-10-04T09:26:37.642+00:00`) were Win **19.611%**, Podium **90.944%**, Top10 **90.944%**, Points **90.944%**. These are historical experimental estimates, not observed frequencies or validated chances.

Modern Sprint uses eight points places while Top10 remains ten classified places. The genuine Singapore Sprint archive verifies that distinction. Unit tests cover DNF/DNS/DSQ, all-retired/non-classified mass, incomplete roster/gaps/pace, confirmed penalties, weather/neutralisation, historical scoring and backward cutoff isolation. Unavailable inputs remain null or explicitly identified model assumptions; measured source gaps are never replaced by imputed gaps in the timing tower.

## Evaluation, not calibration

The unchanged model was rerun on 11 real GP/Sprint archives from 2024 and 2026 at 55 cuts. It produced 49 PARTIAL_INPUTS estimates and six INSUFFICIENT_DATA cuts, principally early neutralised Sprints lacking usable pace. Coverage is 89.09% of cuts. Full market samples, matched baselines, per-progress results and runtimes are in [LIVE_OUTCOME_BACKTEST.json](../evaluare/rapoarte-initiale/live-outcome-backtest.json).

| Metric on model-available cuts | Model | Matched current-leader/order baseline |
|---|---:|---:|
| Winner Top1, 49 cuts | 59.18% | 71.43% |
| Winner in Top3 probabilities | 93.88% | 71.43% |
| Win multiclass Brier, lower better | 0.65361 | 0.57143 |
| Winner log loss | 1.41893 | 7.89458 |

The one-hot baseline's extreme wrong predictions inflate log loss; this is not evidence that the model is generally superior. Model binary Brier: Win 0.03184, Top10 0.12105, Points 0.11964. Conditional expected finishing position is conditional on classification; it is not an unconditional DNF rank. Sampling standard error is distinct from model accuracy.

Existing RaceStrategyService and clean-pace baselines are compared where they have usable candidates. Strategy v1 exposes only Win and may omit candidates, so missing market probabilities are not filled with zeros to fake a joint distribution. No usable pre-race full-field prior with verified earlier timestamps was available; its comparison is explicitly unavailable. Hazard calibration is a pooled historical GP exposure estimate from 2019–2023 transferred to Sprint, not a driver-specific fitted model. No test-set tuning was performed.

The backtest runtime p50/p95 was approximately 20.3/44.8 ms per calculation. The separate [performance run](../evaluare/rapoarte-initiale/live-outcome-performance.json) measures cache reuse, bounded queue/memory and seed variation. Within-race observations are correlated and the sample cannot establish independent calibration. Calibration remains NOT_VALIDATED; current-leader Top1 is better on this sample.

Status: VERIFIED_UNIT_TEST, VERIFIED_INTEGRATION, VERIFIED_HISTORICAL, VERIFIED_BROWSER. Fresh active-session upstream reception remains PENDING_LIVE_SESSION. See [model limitations](../race-control/estimare-rezultat/limitari.md).
