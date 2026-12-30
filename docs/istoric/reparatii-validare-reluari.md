# Historical replay and map repair

The existing measured map and attached clickable labels are retained. Labels stay close to their own dots; overlapping labels are allowed rather than displaced into a misleading order. No path-following simulation replaces source coordinates.

## Repair

`race_control_service.load` validates archive identity, roster, finite coordinates and session time bounds, then sorts/deduplicates each driver's measurements. Unknown roster entries and out-of-window points are removed. The frame still returns an adaptive position buffer appropriate to replay speed. A buffer can contain a following sample for interpolation, but a car is not shown before its first applicable observation.

`race-control-engine.js` interpolates only between valid neighboring samples separated by at most three seconds. A short missing update can be held; after 2.5 seconds it is visibly delayed and after ten seconds it is unavailable/hidden. It does not bridge long gaps with fictitious travel. Backward seek resets buffers; session reset clears geometry, markers and tracks. Missing current coordinates show an explicit map explanation even when timing remains available.

The HUD distinguishes replay from live and reports positioned/roster count, interpolated, delayed and unavailable counts. Its tooltip includes the latest applicable measurement UTC. A displayed point's `data-sample-at` is its past source sample, not a future interpolating endpoint. Discrete interpolation is disclosed, not called continuous measured GPS or fresh live data.

## Actual sessions

`scripts/verify_race_control_repair.py` uses genuine stored archives through Flask, Spring and headless Chrome. Exact per-driver before/after transforms, applicable timestamps and states are saved in [RACE_CONTROL_REPAIR_BROWSER.json](../verificari/race-control-repair-browser.json).

| Session | Key | First cursor UTC | Coverage | Change over about two seconds |
|---|---|---|---|---|
| United States 2026 Qualifying | 11392 | 24 Oct 21:10 | 22/22 | 17 changed position; measured stationary pit cars retained |
| 2026 GP at Kuala Lumpur, local race 209 | 11731 | 4 Oct 08:43:08.064 | 22/22 | All 22 changed position |
| Singapore 2026 Sprint | 11383 | 10 Oct 10:05 | 22 entrants in timing/model | Full-field probability board and separate Top8 points label |
| Abu Dhabi 2024 GP, FastF1 fallback | 9662 | Historical archive | 20 drivers; 244,540 positions; 239,600 car samples | Genuine historical fallback decoded and rendered; browser transport isolation explicitly labelled |

The Kuala Lumpur race is labelled by the application's existing source/database race title; this repair does not silently rewrite calendar records. Precise cursor seconds and source metadata in JSON take precedence over rounded display times above.

Both GP/Q tests cover pause/resume, 2×/5× speed, backward seek, selected-driver persistence, telemetry no later than cursor and switching to Russell. The preserved regression script additionally checks real yellow/clear events, 30× replay through SQ breaks, actual delayed GP finish, published winner/HD photo, sectors, separate-window independence and five viewport widths.

## Pit lane and temporal boundaries

Start/finish and cyan pit-lane landmarks remain measured geometry from existing `track_geometry_service.py`. In replay, occupancy comes from a recent measured point relative to that lane; stale/missing location is unknown. Live uses the transmitted InPit flag. Completed pit-duration records do not teleport a car or force its departure. VER is correctly stationary in the qualifying test's observed pit interval. Q1/Q2/Q3 intermissions are not treated as terminal session finishes; replay only stops at the final confirmed terminal boundary.

Final classification is not a prediction input. Laps, sector completions, tyres, weather, flags, incidents and model features remain filtered at the cursor. A published final-result transition is clearly labelled as verified historical result. Archive correction/publication latency cannot be reconstructed; see [limitations](reparatii-limitari.md).

Reproduce with the running :5000/:8090 servers:

```sh
backend-python/.venv/bin/python scripts/verify_race_control_repair.py
backend-python/.venv/bin/python scripts/verify_race_control.py
backend-python/.venv/bin/python scripts/verify_race_control_strategy.py
backend-python/.venv/bin/python scripts/verify_fastf1_archive.py --browser
```

Status: VERIFIED_HISTORICAL and VERIFIED_BROWSER. Public active-session position availability remains PENDING_LIVE_SESSION.
