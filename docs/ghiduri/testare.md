# Testing

The October 26 repair's final results and command inventory are in [RACE_CONTROL_REPAIR_VERIFICATION.json](../verificari/race-control-repair-verification.json). Python including Selenium: 255 passed; Java: 34 passed; Node: 19 passed. Real historical browser checks and controlled live/HTTP fixtures have separate evidence scopes. No active public live test is claimed.

Additional repair regressions, with both local servers running:

```sh
backend-python/.venv/bin/python scripts/verification/verify_race_control_repair.py
backend-python/.venv/bin/python scripts/verification/verify_telemetry_repair_browser.py
backend-python/.venv/bin/python scripts/verification/verify_replay_navigation.py
backend-python/.venv/bin/python scripts/verification/verify_fastf1_archive.py --browser
```

The first script uses genuine GP/Q/Sprint archives. The next two explicitly inject loading/anomalous/missing-coordinate and eligible/stale/expired-live HTTP states in Chrome; they do not write fixtures into production caches. FastF1 uses genuine historical measurements with isolated primary-failure/browser transport fixtures. Build before starting the Spring jar; stop it before replacing its archive during another package build.

```sh
backend-python/.venv/bin/python -m pytest backend-python/tests -q
mvn -f frontend-java/pom.xml clean test package
node --test scripts/tests/race-control-engine.test.js
```

The preserved application includes Race Control, track geometry, replay, strategy estimates, published weekend/Sprint predictions, news, CRUD and reports. Session refresh tests cover forced schedule acquisition, all public sessions, partial source failures, job deduplication and persistent metadata.
# Race Control integration verification

New offline cases are in `tests/race_control/test_timing_integration.py`: source identity, UTC/future ordering, null/false/tombstones/sparse slots, bounded decompression, RPM, missing channels, retry access denial, archive isolation, STALE checkpoint recovery, weather ranges and provisional scoring. Run the original suites plus `scripts/verification/verify_timing_integration.py`, `scripts/verification/verify_timing_buffers.py`, `scripts/models/backtest_race_strategy.py` and `scripts/verification/verify_live_sources.py`. Real live access is not inferred from these fixture/replay tests. Current reports and limitations are linked in [live-raport-integrare.md](../istoric/live-raport-integrare.md).

## Joint outcome verification

```sh
RUN_SELENIUM=1 backend-python/.venv/bin/python -m pytest backend-python/tests -q
(cd frontend-java && ./mvnw -B test package)
node --test scripts/tests/*.test.js
backend-python/.venv/bin/python scripts/models/backtest_live_outcomes.py
backend-python/.venv/bin/python scripts/models/plot_live_outcome_evaluation.py
backend-python/.venv/bin/python scripts/verification/verify_live_outcome_performance.py
backend-python/.venv/bin/python scripts/verification/verify_live_outcome_browser.py
backend-python/.venv/bin/python scripts/verification/verify_live_completion_browser.py
backend-python/.venv/bin/python scripts/verification/verify_race_control.py
backend-python/.venv/bin/python scripts/verification/verify_race_control_strategy.py
backend-python/.venv/bin/python scripts/verification/verify_timing_integration.py
```

Run Flask :5000 and rebuilt Spring :8090 for browser scripts. Chrome/Selenium and loopback network permissions are required. Tests use temporary databases or read-only historical labels; source caches and screenshots are verification artifacts. The current outcome suite covers full-field probability invariants, missing data, DNF/DNS/DSQ, historical scoring, deterministic seeds, cache concurrency/bounds, cancellation, published/provisional results, malformed configuration, cutoff leakage and backward seek. Real historical/Chrome evidence and exact counts are in [completion report](../istoric/estimare-raport-finalizare.md). Live-mode fault fixtures, including the 20-second backend timeout, do not establish active upstream live access.
