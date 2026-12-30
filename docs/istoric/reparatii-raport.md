# Race Control repair — final A–H report

Evidence snapshot: 2026-10-26T19:38:16.457986+00:00. The existing project is repaired in place; this report distinguishes implementation, unit/integration tests, genuine history, browser behavior and active-live acceptance.

## A. Repository

Branch **codex/live-outcome-probabilities**, initial and final HEAD **53f611ec9f0817931eba713b22724fb8f8e5dd71**. Remote main was checked read-only and matches this HEAD. All **61** original modified/untracked paths remain. The three newer local outcome engine files and their existing tests are byte-for-byte preserved, verified against initial SHA-256 hashes. Existing valid changes were extended, not reset. There was no pull/reset/clean, nested Git/submodule creation, commit or publication. The ignored old inner repository remains ignored.

Changed tracked paths in this repair (relative to the initial dirty snapshot, including previously clean files):

- `README.md`
- `backend-python/api/race_control_routes.py`
- `backend-python/data_sources/race_control_sources.py`
- `backend-python/services/race_control_checkpoint.py`
- `backend-python/services/race_control_service.py`
- `docs/API.md`
- `docs/FASTF1_ARCHIVE_VERIFICATION.json`
- `docs/LIVE_BACKTEST_RESULTS.json`
- `docs/LIVE_BROWSER_VERIFICATION.json`
- `docs/LIVE_COMPLETION_BROWSER.json`
- `docs/RACE_CONTROL.md`
- `docs/RACE_CONTROL_VERIFICATION.json`
- `docs/RACE_STRATEGY_VERIFICATION.json`
- `docs/TESTING.md`
- `docs/evaluation/LIVE_BACKTEST_RESULTS.json`
- `docs/screenshots/fastf1-replay-verified.png`
- `docs/screenshots/race-control-desktop.png`
- `docs/screenshots/race-control-gp-start.png`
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
- `frontend-java/frontend-java/src/main/java/com/f1predictor/frontendjava/controller/RaceControlController.java`
- `frontend-java/frontend-java/src/main/resources/static/css/race-control.css`
- `frontend-java/frontend-java/src/main/resources/static/js/race-control-engine.js`
- `frontend-java/frontend-java/src/main/resources/static/js/race-control.js`
- `frontend-java/frontend-java/src/main/resources/templates/race-control.html`
- `frontend-java/frontend-java/src/test/java/com/f1predictor/frontendjava/FrontendRenderingTests.java`
- `scripts/verify_fastf1_archive.py`

Existing untracked paths extended or refreshed in this repair (their initial work was preserved):

- `docs/LIVE_OUTCOME_API.md`
- `docs/LIVE_OUTCOME_LIMITATIONS.md`
- `docs/LIVE_OUTCOME_UI.md`
- `docs/evaluation/LIVE_OUTCOME_BACKTEST.json`
- `docs/evaluation/LIVE_OUTCOME_BROWSER.json`
- `docs/evaluation/LIVE_OUTCOME_PERFORMANCE.json`
- `docs/screenshots/live-outcomes-desktop.png`
- `docs/screenshots/live-outcomes-mobile.png`
- `frontend-java/frontend-java/src/main/resources/static/js/race-control-outcomes.js`

Created paths in this repair (newer outcome files already present before this repair are deliberately excluded):

- `backend-python/data_sources/car_telemetry.py`
- `backend-python/tests/test_car_telemetry.py`
- `backend-python/tests/test_replay_navigation.py`
- `docs/RACE_CONTROL_OUTCOME_FIX.md`
- `docs/RACE_CONTROL_REPAIR_AUDIT.md`
- `docs/RACE_CONTROL_REPAIR_BROWSER.json`
- `docs/RACE_CONTROL_REPAIR_LIMITATIONS.md`
- `docs/RACE_CONTROL_REPAIR_REPORT.md`
- `docs/RACE_CONTROL_REPAIR_VERIFICATION.json`
- `docs/RACE_CONTROL_REPLAY_NAVIGATION.md`
- `docs/RACE_CONTROL_REPLAY_NAVIGATION_VERIFICATION.json`
- `docs/RACE_CONTROL_REPLAY_VALIDATION.md`
- `docs/RACE_CONTROL_TELEMETRY_BROWSER.json`
- `docs/RACE_CONTROL_TELEMETRY_FIX.md`
- `docs/evaluation/RACE_CONTROL_RAW_ANOMALY.json`
- `docs/screenshots/repair-q-desktop.png`
- `docs/screenshots/repair-r-desktop.png`
- `docs/screenshots/repair-replay-mobile.png`
- `frontend-java/frontend-java/src/main/resources/static/js/race-control-replays.js`
- `scripts/tests/race-control-repair.test.js`
- `scripts/verify_race_control_repair.py`
- `scripts/verify_replay_navigation.py`
- `scripts/verify_telemetry_repair_browser.py`

The initial dirty-file hash manifest and binary diff were saved locally before editing. The [verification JSON](../verificari/race-control-repair-verification.json) inventories updated pre-existing dirty paths separately from created repair files.

## B. Bugs identified and fixed

The [audit](reparatii-audit.md) contains exact symptoms, reproductions, source locations, root causes, changes, regression evidence and final statuses, plus a 22-field completeness matrix.

- OpenF1 itself returned throttle/brake 104. Shared normalization now rejects unsupported codes, explicitly decodes binary brakes and keeps valid zeros; independent renderer defense uses the same constraints.
- Legacy six/seven-column car caches lacked schema/scope identity and could drop RPM. Version 2 validates shape/provider/session/driver, migrates with retained original and refreshes missing RPM without global deletion.
- Selected telemetry could remain from another driver/cursor. Readouts/charts now choose a past applicable sample, clear immediately on selection/seek, reject late responses and disclose source UTC/age.
- A paused viewer never repolled an unfinished telemetry download, and a same-timestamp RPM update could be skipped. Loading state and sample-value identity now drive continued polling/rendering.
- Old map points/geometry could survive missing data or session reset. Scoped samples, bounded interpolation, delayed/unavailable handling and reset remove that misleading persistence.
- FP/Q showed an unnecessary empty outcome table and duplicated strategy text. Compact NOT_A_RACE guidance retains map/timing and offers GP/Sprint shortcuts; errors are explicit.
- Replay navigation was absent; manual session changes could retain an old absolute cursor. The verified archive chooser, explicit modes and reset URL rules isolate timelines. Return to live revalidates, and lookup failure cannot reuse stale eligibility.
- A stale connection with a RUNNING phase could trigger a live-join transition. Fresh LIVE status is now required. Identical tyre graphics explicitly identify their one set-level estimate.

## C. Historical replay

Genuine **US 2026 Q (11392)** and **GP 11731** each showed **22/22** measured-position drivers. In approximately two seconds, **17** Q drivers and **22** GP drivers changed coordinates. Q stationary cars, including selected VER at the pit, were not artificially animated. Exact per-driver transforms and source-sample times are saved in [browser evidence](../verificari/race-control-repair-browser.json).

Pause/resume, 2×/5× and the preserved 30× SQ-intermission regression passed. Backward seek excludes future display samples and preserves driver selection. Source-only interpolation is capped at three-second sample gaps; delayed samples expire rather than drift. Missing-coordinate HTTP fixtures show timing with an explicit empty map. Start/pit paths and close clickable labels remain measured reference geometry. The actual delayed GP finish/winner transition and separate viewer independence passed.

FastF1's genuine **2024 Abu Dhabi GP 9662** fallback decoded **20 drivers, 1,035 laps, 244,540 position and 239,600 car samples**, matching OpenF1's roster and winner. Primary-failure/browser transport fixtures are identified separately in [FastF1 evidence](../verificari/fastf1-archive-verification.json). Missing live position/car channels remain a provider limit, not simulated motion. [Detailed replay report](reparatii-validare-reluari.md).

## D. Telemetry

OpenF1 named fields, FastF1 named columns and public SignalR channels 0/2/3/4/5/45 use the shared seven-column contract. Speed, neutral gear, RPM and pedal zero remain valid. Throttle/brake 104 become null with invalid-source evidence; they are not clipped to 100. Binary brake is not pressure. Raw 2026 aero codes are not assigned undocumented semantics.

The actual 104 source response is retained in [raw evidence](../evaluare/rapoarte-initiale/race-control-raw-anomaly.json). Versioned scoped caches preserve originals on migration and retry RPM enrichment. Paused loading, same-timestamp RPM, driver switching, malformed caches, source identity, future/out-of-order SignalR and backward seeks passed regression checks. Source sample UTC, age, availability and rejected fields are visible. Upstream FastF1 boolean brake conversion can lose the original numeric code; this is disclosed. [Complete contract/fix](reparatii-telemetrie.md).

## E. Outcome probabilities

**race-outcome-v1**, **1,800 draws**, seed **42**, **EXPERIMENTAL / NOT_VALIDATED**. The existing full-field engine remains unchanged. GP frame → features → simulation → worker/cache → Flask → Spring → browser produces actual estimates; five real GP cuts each represented **all 22 drivers**. Win ≤ Podium ≤ Top10 and market bounds are tested, and Sprint Points is Top8 rather than Top10. Expected finish and Win trend remain available. No future classification is a predictor. Stale live inputs withhold fresh estimates.

Example: VER's genuine historical output at the five GP cuts (these are model outputs, not calibrated observed chances):

| Elapsed cut | Feature cutoff UTC | Win | Podium | Top10 | Points | Field / status |
|---|---|---:|---:|---:|---:|---|
| 10% | 2026-10-04T08:43:43.619600+00:00 | 18.833% | 36.111% | 74.778% | 74.778% | 22 / PARTIAL_INPUTS |
| 25% | 2026-10-04T08:59:48.878000+00:00 | 16.444% | 36.611% | 76.500% | 76.500% | 22 / PARTIAL_INPUTS |
| 50% | 2026-10-04T09:26:37.642000+00:00 | 19.611% | 90.944% | 90.944% | 90.944% | 22 / PARTIAL_INPUTS |
| 75% | 2026-10-04T09:53:26.406000+00:00 | 5.056% | 96.056% | 96.056% | 96.056% | 22 / PARTIAL_INPUTS |
| 90% | 2026-10-04T10:09:31.664400+00:00 | 2.222% | 95.889% | 97.056% | 97.056% | 22 / PARTIAL_INPUTS |

All driver outputs and snapshot IDs are retained in [repair browser JSON](../verificari/race-control-repair-browser.json). [Full evaluation](../evaluare/rapoarte-initiale/live-outcome-backtest.json) covers **11 sessions / 55 cuts**, **49 estimates / 6 INSUFFICIENT_DATA**, coverage **89.09%**. Model Win Top1 **59.18%**, Top3 **93.88%**, multiclass Win Brier **0.65361**, winner log loss **1.41893**. Binary Brier: Win **0.03184**, Top10 **0.12105**, Points **0.11964**. The matched leader baseline wins Top1 **71.43%**, so this model is **not established as better**. Matched clean-pace Top1 **38.78%** on 49 cuts; existing strategy Top1 **54.84%** on 31 common cuts. Strategy lacks the other markets and sometimes candidates, so its missing outputs are not converted into zeros. A valid earlier full-field pre-race prior is unavailable; no comparison was invented.

Backtest calculation p50/p95 ~**20.3/44.8 ms**. Latest real-browser Spring frame median **67.5 ms**, bounded observed maximum **79.0 ms**. Dedicated performance check: cold outcome ~**30.6 ms**, shared cached result p50 ~**0.138 ms**, traced peak **3902053 bytes** and **0** worker errors. These are local measurements, not load guarantees or total-process RSS.

Calibration is NOT_VALIDATED; correlated cuts from eleven sessions cannot justify a calibrated claim. No test-set tuning was performed. [Outcome repair and detailed limits](reparatii-estimare.md).

## F. Navigation

**REPLAY** is always in the masthead, including before a future start and while disconnected/delayed/live. A bounded verified-local archive list prefers this weekend then recent history, including a GP; Calendar loads additional history. Past schedule alone never implies a verified archive. Empty/one/multiple/corrupt/future archive behavior is tested.

Replay opens **paused in the same window**, with explicit REPLAY identity and its own timeline. LIVE → another race REPLAY → revalidated Return to live passed a clearly identified HTTP fixture. Expired or failed live eligibility stays in replay with an explanation. Separate-window links retain standalone/return identity; real cross-weekend navigation, back and reload passed. Invalid session keys cannot silently start another feed. [Navigation contract/evidence](reparatii-navigare-reluari.md).

## G. Tests

Final command results; counts denote tests, browser scenarios, historical cuts or seed/draw runs as described. All commands were actually executed. Repeated runs replace their evidence report; fixture scope is stated rather than claimed as active live.

| Executed command | Result | Count | Scope / limitation |
|---|---|---:|---|
| `RUN_SELENIUM=1 backend-python/.venv/bin/python -m pytest backend-python/tests -q` | PASS | 255 | All backend tests including the local Selenium fixture; final 255 passed in 7.70s. |
| `(cd frontend-java/frontend-java && ./mvnw -q test)` | PASS | 34 | 33 rendering/proxy tests plus one Spring application test; zero failures/errors/skips. |
| `node --test scripts/tests/*.test.js` | PASS | 19 | Engine, outcome board and telemetry/navigation helpers. |
| `(cd frontend-java/frontend-java && ./mvnw -q -DskipTests package)` | PASS | 1 | Final jar built while server stopped, then restarted. Tests executed separately. |
| `backend-python/.venv/bin/python scripts/verify_race_control_repair.py` | PASS | 20 | Genuine GP/Q/Sprint, five cuts, 22-driver motion, five widths and replay navigation. |
| `backend-python/.venv/bin/python scripts/verify_telemetry_repair_browser.py` | PASS | 4 | Explicit asynchronous/zero/anomaly/no-position HTTP fixtures; not real live reception. |
| `backend-python/.venv/bin/python scripts/verify_replay_navigation.py` | PASS | 7 | Explicit live eligibility/staleness/expiration/network-error fixtures with a genuine archive destination. |
| `backend-python/.venv/bin/python scripts/verify_live_completion_browser.py` | PASS | 27 | 27 explicit control/connection/error fixtures, including 20-second timeout. |
| `backend-python/.venv/bin/python scripts/verify_timing_integration.py` | PASS | 8 | Genuine historical driver/constructor projection, diagnostics, preserved refresh, absent removed pages. |
| `backend-python/.venv/bin/python scripts/verify_race_control.py` | PASS | 12 | Genuine FP1 flags/sectors/telemetry, five widths, standalone and actual delayed GP result transitions. |
| `backend-python/.venv/bin/python scripts/verify_race_control_strategy.py` | PASS | 9 | Genuine SQ intermissions/30x playback, wear, incidents, race strategy and widths. |
| `backend-python/.venv/bin/python scripts/verify_live_outcome_browser.py` | PASS | 25 | Genuine GP/Sprint board plus explicitly marked fault/live API states, sorting/selection/seek/mobile. |
| `backend-python/.venv/bin/python scripts/verify_fastf1_archive.py --browser` | PASS | 1 | One genuine 20-driver archive; isolated primary-failure and browser transport fixtures, not active live. |
| `backend-python/.venv/bin/python scripts/backtest_live_outcomes.py` | PASS | 55 | 11 real sessions, 49 estimates, 6 intentional INSUFFICIENT_DATA; not calibrated. |
| `backend-python/.venv/bin/python scripts/backtest_race_strategy.py` | PASS | 20 | Four sessions at five cuts, 16 strategy estimates; descriptive correlated sample. |
| `backend-python/.venv/bin/python scripts/verify_live_outcome_performance.py` | PASS | 10 | Ten seed/draw runs plus bounded queue/cache checks; traced allocations, not whole app RSS. |
| `git diff --check` | PASS | 1 | Whitespace/conflict sanity check; no git mutation. |

Initial baseline: **226 Python / 33 Java / 14 Node** passed before repairs. Early restricted socket/Mockito attempts required local-process permission and were rerun successfully. During iteration, the paused telemetry regression timed out and was fixed; the navigation test was corrected to dismiss the existing start overlay before clicking; an erroneous test-only empty-map selector was corrected. A running-jar replacement caused a temporary Spring class-loader error; stop/build/restart resolved it before successful final regressions. **No unresolved test failures.** The explicit 20-second timeout scenario intentionally simulates a backend failure and passes when the UI explains it.

Screenshots were inspected at desktop and mobile sizes. Five widths **320 / 390 / 768 / 1440 / 1920 px** have no page overflow; the replay dialog remains contained. Genuine repair images: [GP](../screenshots/repair-r-desktop.png), [Q](../screenshots/repair-q-desktop.png), [mobile chooser](../screenshots/repair-replay-mobile.png). Browser reports have no unexpected severe JavaScript errors.

## H. Final verification status

| Capability | Status |
|---|---|
| Canonical telemetry and cache migration | IMPLEMENTED, VERIFIED_UNIT_TEST, VERIFIED_INTEGRATION |
| Genuine OpenF1/FastF1 replay and synchronized GP/Q map | VERIFIED_HISTORICAL, VERIFIED_BROWSER |
| GP/Sprint full-field probability pipeline | VERIFIED_UNIT_TEST, VERIFIED_INTEGRATION, VERIFIED_HISTORICAL, VERIFIED_BROWSER |
| Replay/return navigation and responsive controls | IMPLEMENTED, VERIFIED_UNIT_TEST, VERIFIED_INTEGRATION, VERIFIED_BROWSER |
| Real public timing/car/position reception in an active session | PENDING_LIVE_SESSION |
| Independently measured per-wheel wear/component damage; distributed worker; independently calibrated probability model | NOT_IMPLEMENTED |

Both local servers are left running at Flask :5000 and Spring :8090. Tools **Update all sessions** remains; removed OCR/Live Timing platform pages remain absent. Live access cannot be guaranteed from historical or fixture evidence. Read [remaining limitations](reparatii-limitari.md) before interpreting missing channels or estimated probabilities.
