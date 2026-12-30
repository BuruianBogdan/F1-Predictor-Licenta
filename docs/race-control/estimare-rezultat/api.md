# Live outcome frame contract

The existing `GET /race-control/{race_id}/{session_key}/frame?mode=REPLAY&at=<unix>&driver=<number>` (Flask) and Spring `/race-control/api/...` proxy return an additive `outcome_probabilities` object. Existing `race_forecast`, projections, map, tower and diagnostics contracts remain intact. No additional recurring request is required.

| Field | Meaning |
|---|---|
| status / mode / session_key / meeting_key | Model state and isolated LIVE/REPLAY session identity |
| model_version / configuration_id / snapshot_id | Algorithm, configuration SHA and normalized input SHA |
| model_type / calibration_status | MONTE_CARLO_EXPERIMENTAL / NOT_VALIDATED; published results use PUBLISHED_CLASSIFICATION |
| feature_cutoff_utc / generated_at_utc | Event-time information boundary and actual computation time |
| requested_cutoff_utc / prediction_age_seconds / data_age_seconds | Hydrated request, computation age, source observation age; separate concepts |
| simulations / seed / runtime_ms | Draw count, reproducibility and measured compute duration |
| coverage | Entered, modelled, observed pace/gap, fallback and critical missing counts |
| predictions | All participant rows; null values for unavailable markets |
| no_classified_winner_probability | Explicit draw mass without a valid running classified winner |
| hazard_model / prior_status / source / assumptions | Statistical/data provenance and declared scenario limitations |
| points_rule / points_table / expected_points_note | Full-distance scenario table and any withheld expected-points reason |
| performance | Cache hits/misses, computations, duplicate pending reuse and memory bounds; process-local counters |

Each driver row contains identity, current `position`, classification/input state, missing/fallback lists, four probabilities as fractions [0,1], conditional `expected_position`, optional `expected_points`, `finish_probability`, `classified_probability`, `position_distribution` with all numbered slots plus `non_classified`, and per-market `sampling_standard_error`. `0` is a calculated zero; `null` means not calculated. No source GPS, fabricated telemetry or individual simulation paths are included.

| Status | Behaviour |
|---|---|
| NOT_A_RACE | FP/qualifying does not forecast that session as a GP |
| WAITING_FOR_START | No observed race laps yet |
| INSUFFICIENT_DATA | Roster or critical shared distribution inputs missing; keep rows and null markets |
| PARTIAL_INPUTS | Coherent full-field estimate uses declared missing-data/nominal-distance assumptions |
| COMPUTING | Worker pending/debounced; nulls or an explicitly older same-session estimate |
| ESTIMATE | Valid experimental full-field model input |
| STALE_INPUTS | Current live data unavailable; any retained values are last-known |
| PROVISIONAL_RESULT | Finish/suspension requires a verified classification or known restart/distance |
| FINAL_RESULT | Complete mapped published classification; deterministic result, not a forecast |
| SESSION_CANCELLED | No race outcome prediction |
| MODEL_UNAVAILABLE | Invalid configuration or no eligible retirement baseline |
| ERROR | Outcome calculation failed; existing timing remains usable |

Numerical malformed feature input is contained in the outcome object rather than crashing the frame. Final classification is accepted only through existing result verification and full identity mapping. Legacy latest-result replay is explicitly identified by verification scope and note. Source-fresh LIVE is required for live estimates; opening a transport or clicking Start Live alone is insufficient.

Use `LIVE_OUTCOME_SIMULATIONS=1800` and `LIVE_OUTCOME_SEED=42` in the local environment if overriding defaults. No credentials or additional paid source are introduced by this feature.
# Repair verification update

The model field remains additive and its engine version is unchanged. GP archive 11731 returns 22-driver PARTIAL_INPUTS estimates at five real cuts; Singapore Sprint independently labels Top8 scoring. Non-race contexts remain NOT_A_RACE. Telemetry now adds a separate versioned `telemetry_context`, and the archive chooser has an independent read-only endpoint; neither changes probability units or adds model polling endpoints. See [API additions](../../arhitectura/api.md), [outcome verification](../../istoric/reparatii-estimare.md), and [final repair verification](../../verificari/race-control-repair-verification.json).

