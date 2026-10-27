# Race Control repair audit — 26 October 2026

Initial branch `codex/live-outcome-probabilities`, HEAD `53f611ec9f0817931eba713b22724fb8f8e5dd71`. The remote main ref was checked read-only and matches this HEAD. Sixty-one existing modified/untracked files include the newer outcome model; they are preserved. Initial hashes and a binary diff were recorded locally before editing. No pull/reset/clean, nested Git repository, commit or publication is part of this repair.

Baseline commands: Python suite including the local Selenium fixture, Maven test/package, and all Node renderer tests. Restricted-environment Selenium/socket and Mockito attach failures are retried with the required local process permissions; final results are recorded separately.

| Symptom | Reproduction / actual cause | Source | Corrective action / validation |
|---|---|---|---|
| Throttle/brake 104% | Confirmed in real `11392-car-3` / `-23` and other cached archives. Raw OpenF1 values pass through without normalization; 104 is not a documented percent or binary brake state. | race_control_service.telemetry / ingest; JS render | Canonical per-provider validation, null invalid values, explicit brake decoding; source/cache/UI regression tests |
| Missing RPM / incompatible caches | Several legacy caches have six columns, newer ones seven; neither has schema or session/driver/provider identity. | telemetry cache loader | Scoped versioned cache migration, retained original, background RPM refresh, no global deletion |
| Wrong/stale telemetry after driver/seek | Renderer uses the last frame sample, not animation-clock sample, and retains old values until HTTP returns. Some old cache timestamps precede the session by days. | JS pick/render; telemetry loading | Clear immediately, select only sample ≤ cursor, show sample UTC/age/state, validate cache scope |
| Apparently frozen map | Position buffers are correctly measured but frames cover only eight past seconds. Backward 30× replay/long poll gaps can outpace the buffer. Stale points remain shown indefinitely; HUD calls replay positions “fresh”. | frame locations; samplePosition / MapRenderer | Validate all-driver temporal coverage, bound interpolation/holds, explicit measured/interpolated/delayed/unavailable HUD; preserve truly stationary pit cars |
| Outcome tables on Q/FP | NOT_A_RACE is valid, but full roster null table and generic initial WAITING dominate UI. | outcome Board / session selection | Compact explanation and eligible Race/Sprint shortcuts; initialize truthful pre-connection status |
| Predictions appear absent | Local engine exists and is integrated, unlike remote main; selected future FP/Q cannot legitimately generate race forecasts. Verify GP/Sprint frames at real cuts before changing equations. | local live_outcome_* / frame / proxy | Retain engine, verify full-field probabilities, worker/cache and backward seek through real API/browser |
| No historical navigation from future/live session | Masthead has diagnostics/popout/fullscreen only; session selector is limited to selected weekend. | template/controller/catalog | Persistent REPLAY chooser, same-weekend archived first, bounded verified local/discovered history, explicit same-window navigation and return-live context |
| Repeated strategy explanation | Non-estimate note is rendered into both outlook-context and outlook-note. | renderStrategy | Render explanation once |
| Four identical wear values | Existing model has one set-level index, already disclosed in footnote. | renderStrategy / tyre inspector | Strengthen visible set-level label; do not invent independent sensors |

## Completed repairs and regression result

| Issue | Exact edited location | Validation | Final status |
|---|---|---|---|
| Raw 104 and zero handling | `data_sources/car_telemetry.py`; `race_control_sources.py`; `race_control_service.ingest_public/ingest/telemetry`; `race-control-engine.js` | Bounded actual upstream response; unit source/cache tests; invalid-value and all-zero browser fixtures | VERIFIED_UNIT_TEST, VERIFIED_HISTORICAL, VERIFIED_BROWSER |
| Legacy schema/identity/RPM | `cached_series`; `RaceControlService.telemetry`; checkpoint loader | Six/seven-column migration/backup, wrong-session/provider/driver and malformed-v2 tests; real FastF1 archive | VERIFIED_UNIT_TEST, VERIFIED_HISTORICAL |
| Paused asynchronous car load stays Loading | `race-control.js animate`, `renderTelemetry`; additive frame `telemetry_context.loading` | Explicit paused browser fixture advances from LOADING through RPM-null to RPM-zero at the same timestamp | VERIFIED_INTEGRATION, VERIFIED_BROWSER |
| Wrong selection/cursor values | `race-control.js pick/clearTelemetry/renderTelemetry`; `sampleTelemetry` | Immediate reset before delayed response, real GP/Q driver switching/backward seek, no future sample | VERIFIED_UNIT_TEST, VERIFIED_BROWSER |
| Stale/missing map points and old track retention | `RaceControlService.load`; `race-control-engine.js samplePosition/MapRenderer` | Real GP and Q, all-driver before/after coordinates, bounded gaps, stationary pit points, missing-coordinate fixture | VERIFIED_UNIT_TEST, VERIFIED_HISTORICAL, VERIFIED_BROWSER |
| Q/FP outcome clutter; generic waiting/error | `race-control-outcomes.js`; `race-control.js selectSession/loadCatalog/connect`; template/CSS | Compact NOT_A_RACE plus shortcuts; future start gate; error clears model; genuine GP/Sprint model output | VERIFIED_HISTORICAL, VERIFIED_BROWSER |
| Duplicate explanatory paragraph | `race-control.js renderStrategy` | Real qualifying browser assertion: one explanation, empty duplicate note | VERIFIED_BROWSER |
| Missing replay/return navigation | New `race-control-replays.js`; backend/API/Java proxy; template/CSS | Empty/one/many/future/corrupt/cross-weekend; same-window, standalone/back/reload, expired/failed live revalidation | VERIFIED_UNIT_TEST, VERIFIED_INTEGRATION, VERIFIED_BROWSER |
| Old cursor carried to another session | `race-control.js selectSession` | Manual session switching strips cursor/speed/autostart/mode; invalid session refuses autostart | VERIFIED_BROWSER |
| STALE connection announced as live join | `race-control.js poll` | Transition requires connection status LIVE, not merely a RUNNING session phase; separately controlled stale fixture | VERIFIED_INTEGRATION |
| Identical wheel readings imply independent sensors | Template visible set-level disclosure | Java rendering test and existing strategy browser test | VERIFIED_UNIT_TEST, VERIFIED_BROWSER |

The outcome engine itself was already integrated correctly. The three engine files and their existing tests are preserved byte-for-byte; actual GP/Sprint probabilities and their limitations are measured, not replaced to improve benchmark scores. See [outcome repair](RACE_CONTROL_OUTCOME_FIX.md).

## Data completeness, source → normalized frame → rendered field

For each valid applicable observation, source data is downloaded/ingested, retained in the frame and rendered. The table classifies a *missing* value; it does not claim every channel exists at every cursor. Car `field_states`, telemetry age and feed channel provenance provide machine-readable evidence; other fields use frame source timestamps, diagnostics and the explanations below. Historical corrected records do not prove their original publication latency.

| Field | Source and transformation | Frame / UI | Missing-value classification and finding |
|---|---|---|---|
| Position | OpenF1 position / FastF1 laps / SignalR TimingData Position | `rows.position`; tower/model | NOT_YET_OBSERVED or OUTSIDE_REPLAY_CUTOFF; Q progression follows provider order |
| Gap | Historical intervals / live GapToLeader; Q best-lap delta | `rows.gap`, interval UTC; tower | NOT_AVAILABLE_FROM_PROVIDER for absent historic intervals; STALE after live age limit; model imputation does not alter measured gap |
| Interval | Historical intervals / SignalR interval | `rows.interval`; tower | NOT_AVAILABLE_FROM_PROVIDER in non-race sessions or absent provider channel; STALE live age limit |
| Last lap | Lap completed before cursor / dated live last-lap observation | `rows.last_lap`; tower | NOT_YET_OBSERVED or OUTSIDE_REPLAY_CUTOFF; no future unfinished lap |
| Best lap | Eligible completed laps / provider Q classification once finished | `rows.best_lap`; tower/details | NOT_YET_OBSERVED, OUTSIDE_REPLAY_CUTOFF; deleted laps excluded |
| Sectors 1–3 | Sector completed before cursor / observed TimingData sectors | `laps`, `session_best`, `personal_best`; driver sector table | NOT_YET_OBSERVED or OUTSIDE_REPLAY_CUTOFF; missing earlier sector prevents an invented completion clock |
| Compound | Historical stints / FastF1 compound / live TimingAppData | `rows.compound`; tower/tyres | NOT_YET_OBSERVED or NOT_AVAILABLE_FROM_PROVIDER |
| Tyre age | Known starting age + observed stint laps / live stint age | `rows.tyre_age`; tyre inspector | NOT_YET_OBSERVED; no invented starting age |
| Stop count | Past pit records / collected live pit entries | `rows.pit_stops`, source and events; tower | NOT_YET_OBSERVED; zero is valid; late live join may lack earlier observed entries |
| Pit status | Current measured lane position / live InPit flag | `rows.in_pit`, source; PIT indication | STALE or NOT_AVAILABLE_FROM_PROVIDER when coordinates/lane/flag absent; not inferred from a future pit duration |
| Speed | Named car field / channel 2 | telemetry column 1; readout/chart | INVALID_SOURCE_VALUE, NOT_YET_OBSERVED, STALE or NOT_AVAILABLE_FROM_PROVIDER; zero preserved |
| Gear | Named car field / channel 3 | column 2; N / 1–8 | Same categories; invalid integers rejected; zero is neutral |
| RPM | Named car field / channel 0 | column 6; RPM readout | AVAILABLE_IN_SOURCE_BUT_DROPPED was the legacy six-column cache defect, now refreshable; AVAILABLE_IN_API_BUT_NOT_RENDERED was same-timestamp/paused UI defect, now fixed; otherwise standard missing/stale reasons |
| Throttle | Named field / channel 4 | column 3; pedal readout/chart | INVALID_SOURCE_VALUE for 104; zero retained; no clipping |
| Brake | Explicit source binary decode / channel 5 | column 4; pedal readout/chart | INVALID_SOURCE_VALUE for unjustified codes; no inferred pressure |
| DRS / aero | Raw named code / channel 45 | column 5; year-aware badge | NOT_AVAILABLE_FROM_PROVIDER if absent; raw 2026 code remains raw, not undocumented semantic inference |
| Weather | Historical weather / SignalR WeatherData | `weather`, UTC; strip/details | NOT_YET_OBSERVED, OUTSIDE_REPLAY_CUTOFF, INVALID_SOURCE_VALUE or STALE diagnostics; no rainfall ≠ dry asphalt |
| Track status | Dated Race Control / public TrackStatus | `flag`, hazards, phase; map/legend | NOT_YET_OBSERVED or OUTSIDE_REPLAY_CUTOFF; unknown is not green |
| Race Control | Dated messages with source identity | `messages`; scrolling feed | NOT_YET_OBSERVED or OUTSIDE_REPLAY_CUTOFF; no fabricated messages |
| Incidents | Explicit reported messages | `incidents`, selected condition; feed/body alert | NOT_AVAILABLE_FROM_PROVIDER for measured component damage/injury; absence of a report is not proof of no damage |
| Outcome probabilities | Existing full-field model from applicable timing | `outcome_probabilities`; upper table | MODEL_INSUFFICIENT_DATA, NOT_YET_OBSERVED/start gate, STALE; FP/Q returns NOT_A_RACE, not zeros |
| Championship projection | Official-before-session baseline + provisional order/scoring | `championship_projection`; driver/constructor table | MODEL_INSUFFICIENT_DATA or NOT_YET_OBSERVED; UNVERIFIED_BASELINE explains absent publication history; Q/FP NOT_A_RACE |

No remaining missing channel is filled by fabricated telemetry. Full test commands/counts are in [verification JSON](RACE_CONTROL_REPAIR_VERIFICATION.json) and the [A–H report](RACE_CONTROL_REPAIR_REPORT.md). Real active-session reception remains PENDING_LIVE_SESSION.
