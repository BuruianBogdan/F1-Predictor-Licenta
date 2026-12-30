# Telemetry repair: source values, cache and cursor

## Evidence and cause

The 104 values were present in the actual OpenF1 response, not produced by CSS or an array offset. A bounded request for session 11392, driver 3, returned speed 0, gear 0, RPM 0, throttle 104 and brake 104 at `2026-10-24T20:54:32.418+00:00`. The exact request and response are saved in [raw evidence](../evaluare/rapoarte-initiale/race-control-raw-anomaly.json). Similar values existed in the local car archives. These samples precede the session start and can legitimately describe a stationary car, but 104 is not a usable pedal percentage.

Primary references: [OpenF1 car-data contract](https://openf1.org/docs/), [FastF1 core source](https://github.com/theOehrly/Fast-F1/blob/main/fastf1/core.py), [FastF1 channel decoding](https://github.com/theOehrly/Fast-F1/blob/main/fastf1/_api.py). FastF1 explicitly documents the 104 throttle anomaly. There is no documented 104-to-percentage conversion applied here. FastF1 may already convert its raw brake channel to boolean; an original invalid numeric brake code cannot be recovered after that upstream conversion.

Three additional defects compounded the anomaly: unversioned six/seven-column caches; a renderer taking the last frame sample instead of the sample at the animation cursor; and paused viewers not polling again while an asynchronous car-data job was loading. The render cache also failed to notice RPM enrichment at the same sample timestamp.

## Canonical measured contract

`backend-python/data_sources/car_telemetry.py` owns normalization for OpenF1 archive data, FastF1 historical arrays, public SignalR ingestion and recovered checkpoints. Compact wire order is always:

`[UTC epoch seconds, speed km/h, gear, throttle percent, binary brake percent, raw aero code, RPM]`.

| Field | Accepted values | Invalid / absent |
|---|---|---|
| UTC | Absolute UTC; source session/driver and plausible session window checked | Discard malformed, other-session, future-live or out-of-window samples |
| Speed | Finite 0–450 km/h | null |
| Gear | Integer 0–8; 0 renders N | null |
| RPM | Finite 0–20000 | null |
| Throttle | Finite 0–100 | null; never clipped |
| Brake | false/0 → 0%; true/1/100 → 100% | Other values, including 104 and arbitrary midrange numbers, become null |
| Aero | Integer raw source code 0–255 | null; 2026 displays raw code without claiming undocumented active-aero semantics |

Numeric zero remains distinct from null in normalization, serialization, readouts and charts. NaN/infinity, booleans in numeric fields, malformed strings and impossible values are rejected. OpenF1 uses its named fields; SignalR channels 0/2/3/4/5/45 map explicitly to RPM/speed/gear/throttle/brake/aero. FastF1 uses its named dataframe columns. Binary braking is labelled as such; this is not measured brake pressure.

## Cache migration

Selected-driver car files now use schema version 2, exact column names, provider, session key, driver number, samples and quality metadata. Wrapped rows must contain exactly seven columns. A mismatched scope/version/shape is rejected and refreshed. Valid old six/seven-column lists are normalized before use; original files are retained once as `.json.gz.legacy`. Six-column RPM remains null while a background source refresh is attempted. Available measured channels remain usable on refresh failure, with an explicit error and bounded retry. Writes use unique temporary files and atomic replacement. No global cache deletion is performed.

Inline historical FastF1 samples are validated once per loaded dataset. Checkpoint recovery revalidates telemetry and retains its STALE status. Invalid-source field reasons survive serialized nulls in the versioned cache. Session identity and timestamps are validated; legacy caches had no embedded provider/driver identity, so their filename and selected archive scope are the recoverable evidence, not a cryptographic provenance claim.

## Frame and browser synchronization

The additive `telemetry_context` reports provider, schema, driver, sample UTC, age, field states, rejected fields, legacy refresh state/error and `loading`. Existing frame fields and seven-column samples remain compatible. The backend excludes car samples after the requested cursor; the browser independently chooses the most recent sample at or before its clock. Charts also exclude future values. Samples older than three seconds are marked delayed, and readouts older than ten seconds are withheld.

Driver changes and seeks clear old telemetry immediately. Generation/sequence checks reject late HTTP responses from old selections or sessions. Paused viewers keep polling while telemetry or model workers are computing. The render identity includes all sample values, so a same-timestamp RPM update is displayed. Source UTC/age and invalid-value explanations remain visible.

## Regression evidence

- `backend-python/tests/test_car_telemetry.py`: valid zeros, endpoints, 104, boolean/binary brakes, malformed values, legacy migration and backup, schema/scope corruption, future/out-of-order SignalR and quality reasons.
- `scripts/tests/race-control-repair.test.js`: independent browser-side validation and backward cursor selection.
- `scripts/verify_telemetry_repair_browser.py`: explicit HTTP fixtures for paused asynchronous loading, same-timestamp RPM, all-zero display, 104 rejection, immediate driver reset and missing coordinates. [Results](../verificari/race-control-telemetry-browser.json). These fixtures do not establish actual active live reception.
- Genuine OpenF1 GP/Q browser checks: [repair browser report](../verificari/race-control-repair-browser.json). Genuine FastF1 2024 Abu Dhabi fallback: [source verification](../verificari/fastf1-archive-verification.json).

Final status: VERIFIED_UNIT_TEST, VERIFIED_INTEGRATION, VERIFIED_HISTORICAL, VERIFIED_BROWSER. Actual active SignalR car reception: PENDING_LIVE_SESSION.
