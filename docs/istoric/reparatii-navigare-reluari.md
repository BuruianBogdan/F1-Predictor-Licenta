# Replay and live context navigation

The top-right **↶ REPLAY** action is always present next to diagnostics, separate window and fullscreen. It works on upcoming, disconnected, replay, LIVE and delayed-feed pages. It opens an accessible native dialog with keyboard Escape, visible focus, bounded scrolling and mobile containment.

## Verified archive discovery

`GET /race-control/{race_id}/replays` (Spring proxy `/race-control/api/{race_id}/replays`) inspects at most 128 local complete archive files. It checks session-key/file identity, covered actual end, completion at least 30 minutes ago, driver/lap data and unique database race-date scope. Evaluation-only coordinate-free backtest caches are not advertised as full viewers. Same-weekend sessions appear first, then newest historical sessions, including GP, Sprint and FP/Q/SQ. Ten complete source archives were available during this run.

A past schedule alone is not proof of a downloadable archive. Therefore this chooser lists only verified local complete archives; it does not probe every historical provider session or issue unbounded downloads. Calendar is always offered to select/load another historical weekend through the existing provider workflow. Empty, one-item, many-item, corrupt, incomplete, future and wrong-key archives are covered by tests. When the provider catalog is unavailable and no persisted schedule exists, verified local metadata supplies a truthful replay-only catalog; it never creates a live window.

## Window and identity rules

A chooser link opens in the **same window**, explicitly in REPLAY mode and paused at its own start. It does not reuse the old cursor/speed/session data. Separate window creates an independent viewer; its subsequent replay links preserve `standalone=true` and any return context. Closing the original viewer does not stop the separate one while servers remain running. Back/reload keep explicit URL identity; returning from browser bfcache reloads the viewer to prevent a disposed polling loop.

An invalid session key is an explicit error. It never silently starts another session. Manual session changes remove stale `at`, `paused`, `autostart`, `speed` and `mode` parameters. Initial links still honor their intended replay cursor and state.

## Return to live

Leaving a genuinely eligible live context records only its race/session identity in per-tab session storage and replay link query parameters. The backend revalidates eligibility both when presenting Return to live and when it is clicked. The new viewer uses `mode=LIVE` and the original race/session, without a replay cutoff. The button is hidden while already in live mode or when eligibility expires. A lookup error clears previously valid eligibility and keeps the viewer in replay with an explanation; it cannot reuse a stale positive answer.

Availability does not guarantee that the public provider transmits all channels. A STALE fixture is never announced as a fresh live-join transition. Actual receipt remains a separate validation requirement.

## Regression evidence

- Unit/API: `test_replay_navigation.py`, Java `FrontendRenderingTests`, Node `race-control-repair.test.js`.
- Genuine historical Chrome: future Mexico FP → archive, same/different weekend, multiple archives, Escape, standalone, back/reload, invalid key, five widths. [Results](../verificari/race-control-repair-browser.json).
- Explicit navigation fixtures: eligible/stale LIVE → another race replay → Return to live; empty/one archive; expired return; return lookup failure. [Results](../verificari/race-control-replay-navigation-verification.json). No fixture is presented as observed active live telemetry.

Status: IMPLEMENTED, VERIFIED_UNIT_TEST, VERIFIED_INTEGRATION, VERIFIED_BROWSER. Active public live source: PENDING_LIVE_SESSION.
