"""Canonical measured car samples. Invalid signals are missing, never clipped.

Wire order stays compatible: UTC epoch, km/h, gear, throttle %, binary brake
%, raw aero/DRS code, rpm. 104 is not a documented pedal state in these sources.
"""

import math
from data_sources.timing.timing_contract import utc_stamp, utc_iso

SCHEMA_VERSION = 2
COLUMNS = ['utc', 'speed_kmh', 'gear', 'throttle_percent', 'brake_percent', 'aero_code', 'rpm']
FIELDS = ('speed', 'n_gear', 'throttle', 'brake', 'drs', 'rpm')


def scalar(value):
    if hasattr(value, 'item'):
        try:
            return value.item()
        except (ValueError, TypeError):
            return None
    return value


def signal(value, minimum, maximum, integer=False):
    value = scalar(value)
    if value is None or isinstance(value, bool):
        return None
    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(value) or not minimum <= value <= maximum or integer and not value.is_integer():
        return None
    return int(value) if integer else value


def brake_percent(value):
    value = scalar(value)
    if isinstance(value, bool):
        return 100.0 if value else 0.0
    number = signal(value, 0, 100)
    # These providers expose an on/off brake channel: 0/100 or bool/0/1.
    return 0.0 if number == 0 else 100.0 if number in (1, 100) else None


def channels(values):
    raw = [values.get(k) for k in FIELDS]
    result = [
        signal(raw[0], 0, 450),
        signal(raw[1], 0, 8, True),
        signal(raw[2], 0, 100),
        brake_percent(raw[3]),
        signal(raw[4], 0, 255, True),
        signal(raw[5], 0, 20000),
    ]
    invalid = [name for name, value, parsed in zip(FIELDS, raw, result) if value is not None and parsed is None]
    return result, invalid


def bounds(meta):
    start = utc_stamp(meta.get('timeline_start') or meta.get('date_start'))
    end = utc_stamp(meta.get('timeline_end') or meta.get('date_end'))
    return (start - 1800 if start is not None else None, end + 300 if end is not None else None)


def normalize_series(rows, meta, driver, provider, live=False, now=None):
    lower, upper = bounds(meta)
    points = {}
    issues = {}
    outside = malformed = 0
    invalid_counts = {}
    if not isinstance(rows, list):
        raise ValueError('Car telemetry samples must be a list')
    for row in rows:
        if isinstance(row, dict):
            if (
                row.get('session_key') is not None
                and str(row['session_key']) != str(meta['session_key'])
                or row.get('driver_number') is not None
                and str(row['driver_number']) != str(driver)
            ):
                outside += 1
                continue
            t = utc_stamp(row.get('date'))
            raw = row
        elif isinstance(row, (list, tuple)) and len(row) in (6, 7):
            t = signal(row[0], 0, 1e11)
            raw = dict(zip(FIELDS, list(row[1:]) + ([None] if len(row) == 6 else [])))
        else:
            malformed += 1
            continue
        if t is None:
            malformed += 1
            continue
        if (
            lower is not None
            and t < lower
            or not live
            and upper is not None
            and t > upper
            or live
            and now is not None
            and t > now
        ):
            outside += 1
            continue
        values, invalid = channels(raw)
        if not any(v is not None for v in values):
            malformed += 1
            continue
        points[t] = [t, *values]
        if invalid:
            issues[t] = invalid
        for field in invalid:
            invalid_counts[field] = invalid_counts.get(field, 0) + 1
    quality = {
        'schema_version': SCHEMA_VERSION,
        'provider': provider,
        'session_key': meta['session_key'],
        'driver_number': int(driver),
        'columns': COLUMNS,
        'invalid_counts': invalid_counts,
        'invalid_samples': [[t, issues[t]] for t in sorted(issues)],
        'outside_session_or_identity': outside,
        'malformed_rows': malformed,
    }
    return [points[t] for t in sorted(points)], quality


def cache_payload(points, quality):
    return {
        'schema_version': SCHEMA_VERSION,
        'session_key': quality['session_key'],
        'driver_number': quality['driver_number'],
        'provider': quality['provider'],
        'columns': COLUMNS,
        'samples': points,
        'quality': quality,
    }


def cached_series(payload, meta, driver, provider):
    if isinstance(payload, list):
        values, quality = normalize_series(payload, meta, driver, provider)
        quality.update(
            migrated_legacy=True, requires_rpm_refresh=any(isinstance(r, list) and len(r) == 6 for r in payload)
        )
        return values, quality
    if (
        not isinstance(payload, dict)
        or payload.get('schema_version') != SCHEMA_VERSION
        or payload.get('columns') != COLUMNS
        or payload.get('session_key') != meta['session_key']
        or payload.get('driver_number') != int(driver)
        or payload.get('provider') != provider
    ):
        raise ValueError('Incompatible or incorrectly scoped telemetry cache')
    if not isinstance(payload.get('samples'), list) or any(
        not isinstance(p, list) or len(p) != 7 for p in payload['samples']
    ):
        raise ValueError('Telemetry cache row shape does not match its schema')
    values, quality = normalize_series(payload.get('samples'), meta, driver, provider)
    # Retain the original rejection reasons after nulls have been serialized.
    saved = payload.get('quality', {})
    valid_times = {p[0] for p in values}
    quality['invalid_samples'] = [
        p for p in saved.get('invalid_samples', []) if isinstance(p, list) and len(p) == 2 and p[0] in valid_times
    ]
    quality['invalid_counts'] = saved.get('invalid_counts', quality['invalid_counts'])
    quality['requires_rpm_refresh'] = saved.get('requires_rpm_refresh', False)
    quality['migrated_legacy'] = saved.get('migrated_legacy', False)
    return values, quality


def frame_quality(data, number, at, samples, status):
    provider = data.get('historical_provider') or (
        'public_signalr' if not data.get('complete_archive') else 'openf1_historical'
    )
    quality = data.get('telemetry_quality', {}).get(str(number), {})
    last = samples[-1] if samples else None
    age = max(0, at - last[0]) if last else None
    invalid = next((v for t, v in reversed(quality.get('invalid_samples', [])) if last and t == last[0]), [])
    state = 'NOT_YET_OBSERVED' if not last else 'STALE' if age > 3 else 'AVAILABLE'
    if not last and status == 'UNAVAILABLE':
        state = 'NOT_AVAILABLE_FROM_PROVIDER'
    return {
        'schema_version': SCHEMA_VERSION,
        'driver_number': number,
        'provider': provider,
        'columns': COLUMNS,
        'state': state,
        'sample_utc': utc_iso(last[0]) if last else None,
        'sample_at': last[0] if last else None,
        'age_seconds': age,
        'invalid_fields': invalid,
        'invalid_counts': quality.get('invalid_counts', {}),
        'requires_rpm_refresh': quality.get('requires_rpm_refresh', False),
        'refresh_error': quality.get('refresh_error'),
        'field_states': {
            field: (
                'INVALID_SOURCE_VALUE'
                if field in invalid
                else 'AVAILABLE' if last and last[i + 1] is not None else 'NOT_YET_OBSERVED'
            )
            for i, field in enumerate(FIELDS)
        },
        'note': 'UTC measured samples at or before the selected cursor. Brake is an explicitly decoded on/off signal; aero code is source raw.',
    }
