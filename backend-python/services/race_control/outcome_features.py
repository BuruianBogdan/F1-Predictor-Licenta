"""Immutable, cutoff-filtered inputs for a joint finish simulation.

Measured timing remains separate from imputed model inputs. No location,
telemetry, final classification or future stop is a predictor.
"""

import hashlib, json, math, re, statistics
from dataclasses import dataclass, asdict
from services.race_control.race_strategy_service import RaceStrategyService, finite, stamp
from services.race_control.championship_projection import normalized, points_table
from data_sources.timing.timing_contract import utc_stamp, utc_iso


@dataclass(frozen=True)
class OutcomeSettings:
    simulations: int = 1800
    seed: int = 42
    pace_shrinkage: float = 0.35
    pace_prior_laps: float = 5.0
    min_recompute_seconds: float = 1.0
    cache_entries: int = 64
    pending_limit: int = 4
    training_through: int = 2023

    @classmethod
    def environment(cls):
        import os

        draws = int(os.getenv('LIVE_OUTCOME_SIMULATIONS', '1800'))
        if not 500 <= draws <= 10000:
            raise ValueError('LIVE_OUTCOME_SIMULATIONS must be 500..10000')
        seed = int(os.getenv('LIVE_OUTCOME_SEED', '42'))
        if not 0 <= seed < 2**64:
            raise ValueError('LIVE_OUTCOME_SEED must be an unsigned 64-bit integer')
        return cls(simulations=draws, seed=seed)


def null_prediction(row):
    return {
        **{k: row.get(k) for k in ('driver_number', 'code', 'name', 'team', 'color', 'position', 'entry_id')},
        **{
            k: None
            for k in (
                'win_probability',
                'podium_probability',
                'top10_probability',
                'points_probability',
                'finish_probability',
                'classified_probability',
                'expected_position',
                'expected_points',
                'position_distribution',
                'sampling_standard_error',
            )
        },
        'input_state': 'UNAVAILABLE',
        'missing_fields': row.get('missing_fields', []),
    }


def total_distance(frame, data, length):
    # Public keyframes are current merged state, not replay-time history. Only
    # the frame's already-normalized observation may supply a live LapCount.
    value = frame.get('scheduled_laps') if frame.get('mode') == 'LIVE' else None
    total = int(value) if not isinstance(value, bool) and str(value).isdigit() and 1 <= int(value) <= 500 else None
    source = 'observed LapCount' if total else 'nominal race distance assumption'
    for item in frame.get('_controls', []):
        if (utc_stamp(item.get('date')) or float('inf')) > frame['at']:
            continue
        found = re.search(r'(?:RACE (?:WILL BE|DISTANCE IS)|TOTAL)\s+(\d+)\s+LAPS', item.get('message', '').upper())
        if found:
            total = int(found[1])
            source = 'observed Race Control distance'
    if total is None and finite(length) and length > 0:
        total = math.ceil(
            (
                100
                if frame['meta'].get('session_name') == 'Sprint'
                else 260 if frame['meta'].get('circuit_short_name') == 'Monte Carlo' else 305
            )
            / max(3, length)
        )
    return total, source


def confirmed_penalties(controls, number, at):
    penalty = 0.0
    state = None
    for item in controls:
        if (utc_stamp(item.get('date')) or float('inf')) > at:
            continue
        text = (item.get('message') or '').upper()
        identified = str(item.get('driver_number')) == str(number) or re.search(
            r'\bCAR\s+' + str(number) + r'\b|\b' + str(number) + r'\s*\([A-Z]{3}\)', text
        )
        if not identified:
            continue
        if 'DISQUALIFIED' in text:
            state = 'DSQ'
        if ('WILL NOT START' in text or 'DID NOT START' in text) and state != 'DSQ':
            state = 'DNS'
        if ('RETIRED' in text or 'RETIREMENT CONFIRMED' in text) and state not in ('DNS', 'DSQ'):
            state = 'DNF'
        served = 'PENALTY SERVED' in text
        if served:
            penalty = 0
        match = re.search(r'\b(\d+)\s*(?:SECOND|SECONDS|SEC|S)\s+(?:TIME\s+)?PENALTY\b', text)
        if match and not served and not any(w in text for w in ('INVESTIGATION', 'NOTED', 'NO FURTHER', 'POSSIBLE')):
            penalty += int(match[1])
    return penalty, state


class LiveOutcomeFeatureBuilder:
    def __init__(self, settings=None):
        self.settings = settings or OutcomeSettings()

    def build(self, frame, data, race_id=None, context=None, hazard=None):
        context = context or {}
        at = frame['at']
        meta = frame['meta']
        length = meta.get('circuit_length_km') or context.get('length_km')
        strategy = RaceStrategyService()
        controls = [
            c for c in frame.get('_controls', []) if utc_stamp(c.get('date')) is not None and utc_stamp(c['date']) <= at
        ]
        strategy.build_flags(controls)
        rows = []
        observed_numbers = set()
        history = frame.get('_laps_by', {})
        for raw in frame.get('rows', []):
            n = raw.get('driver_number')
            if isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= 999 or n in observed_numbers:
                continue
            observed_numbers.add(n)
            row = {
                k: raw.get(k)
                for k in (
                    'driver_number',
                    'code',
                    'name',
                    'team',
                    'color',
                    'position',
                    'compound',
                    'tyre_age',
                    'completed_laps',
                    'lap',
                    'in_pit',
                    'pit_stops',
                    'stint_start_lap',
                    'pit_entry_at',
                    'best_lap',
                )
            }
            if not finite(row['position']) or row['position'] != int(row['position']) or row['position'] < 1:
                row['position'] = None
            for k in ('tyre_age', 'completed_laps', 'lap'):
                if not finite(row[k]) or not 0 <= row[k] <= 500:
                    row[k] = None
            row_history = []
            for lap in history.get(n, history.get(str(n), [])):
                end = utc_stamp(lap.get('date_end'))
                begin = utc_stamp(lap.get('date_start'))
                if end is None and begin is not None and lap.get('complete') and finite(lap.get('time')):
                    end = begin + lap['time']
                if end is not None and end <= at:
                    row_history.append({**lap, 'date_end': utc_iso(end)})
            # Existing clean-lap / tyre logic is shared, with no future records.
            safe = {**frame, '_laps_by': {n: row_history}, '_controls': controls}
            estimate = raw.get('tyre_estimate') or strategy.tyre_estimate(safe, raw, length or 5.0)
            clean = strategy.clean_laps(safe, raw)[-8:]
            times = [l['time'] for l in clean]
            pace = statistics.median(times[-5:]) if times else None
            row.update(
                pace=pace,
                pace_consistency=statistics.pstdev(times) if len(times) > 1 else None,
                clean_laps=len(clean),
                degradation=estimate.get('degradation_s_per_lap'),
                degradation_source=estimate.get('degradation_source'),
                tyre_life=estimate.get('estimated_life_laps'),
                wear=estimate.get('wear_percent'),
            )
            gap = raw.get('gap')
            deficit = None
            if row['position'] == 1:
                gap = 0.0
            if isinstance(gap, str):
                found = re.search(r'(\d+)\s*LAPS?', gap.upper())
                if found:
                    deficit = int(found[1])
                    gap = None
            row['gap'] = gap if finite(gap) and gap >= 0 else None
            row['gap_source'] = 'observed interval' if row['gap'] is not None else None
            row['lap_deficit'] = deficit
            row['history'] = row_history
            row['penalty_seconds'], reported = confirmed_penalties(controls, n, at)
            status = reported or raw.get('status')
            if raw.get('condition', {}).get('retired') and status not in ('DNS', 'DSQ'):
                status = 'DNF'
            row['used_compounds'] = sorted(
                {l.get('compound') for l in row_history if l.get('compound')}
                | ({row['compound']} if row.get('compound') else set())
            )
            row['classification_state'] = (
                status if status in ('DNF', 'DNS', 'DSQ') else 'ACTIVE' if row['position'] is not None else 'UNKNOWN'
            )
            row['missing_fields'] = [
                k for k in ('gap', 'tyre_age', 'compound', 'pace', 'completed_laps') if row.get(k) is None
            ]
            row['pit_elapsed'] = (
                math.floor(max(0, at - (utc_stamp(row.get('pit_entry_at')) or at)) / 2) * 2 if row['in_pit'] else 0
            )
            rows.append(row)
        # Entrants with unknown session car numbers remain visible, not invented.
        for entry in context.get('entrants', []):
            match = [
                r
                for r in rows
                if normalized(r['name']) == normalized(entry['name'])
                or r.get('code')
                and r['code'] == entry.get('code')
            ]
            if not match:
                rows.append(
                    {
                        **entry,
                        'driver_number': None,
                        'position': None,
                        'classification_state': 'UNKNOWN',
                        'missing_fields': ['session_identity', 'gap', 'pace', 'completed_laps'],
                        'history': [],
                    }
                )
        leader = min(
            (r for r in rows if r.get('classification_state') == 'ACTIVE' and r.get('position')),
            key=lambda r: r['position'],
            default=None,
        )
        if leader:
            completed = leader.get('completed_laps')
            if completed is None and leader.get('lap') is not None:
                completed = max(0, leader['lap'] - 1)
            # Same-lap crossing differences are measured past intervals, not GPS.
            leader_cross = {l['lap']: utc_stamp(l['date_end']) for l in leader.get('history', []) if l.get('complete')}
            for r in rows:
                if r.get('gap') is None and r.get('classification_state') == 'ACTIVE':
                    common = [l for l in r.get('history', []) if l.get('complete') and l['lap'] in leader_cross]
                    if common:
                        lap = common[-1]
                        delta = utc_stamp(lap['date_end']) - leader_cross[lap['lap']]
                        if 0 <= delta <= 600:
                            r.update(gap=delta, gap_source='observed common-lap crossing (older than current interval)')
        else:
            completed = None
        observed_paces = [
            r['pace'] for r in rows if finite(r.get('pace')) and r.get('classification_state') == 'ACTIVE'
        ]
        field_pace = statistics.median(observed_paces) if observed_paces else None
        active = [r for r in rows if r.get('classification_state') == 'ACTIVE']
        gaps = sorted((r for r in active if r.get('gap') is not None), key=lambda r: r['position'])
        spacings = [
            (b['gap'] - a['gap']) / (b['position'] - a['position'])
            for a, b in zip(gaps, gaps[1:])
            if b['position'] > a['position'] and b['gap'] > a['gap']
        ]
        spacing = statistics.median(spacings) if spacings else None
        for r in rows:
            r['fallbacks'] = []
            if r.get('gap') is None and r.get('position') and spacing is not None:
                nearest = min(gaps, key=lambda k: abs(k['position'] - r['position']))
                r.update(
                    gap=max(0, nearest['gap'] + (r['position'] - nearest['position']) * spacing),
                    gap_source='field observed rank-spacing imputation',
                )
                r['fallbacks'].append('gap')
            if r.get('gap') is not None:
                r['gap'] = round(r['gap'] / 0.25) * 0.25
            if r.get('pace') is None and field_pace is not None:
                r['pace'] = field_pace
                r['fallbacks'].append('pace')
            if r.get('lap_deficit') is None and completed is not None and r.get('completed_laps') is not None:
                # Completed lap difference may include up to one asynchronous crossing.
                r['lap_deficit'] = max(0, completed - r['completed_laps'] - 1)
            if r.get('lap_deficit') and field_pace is not None and r.get('gap') is not None:
                r['gap'] = max(r['gap'], r['lap_deficit'] * field_pace)
            r.pop('history', None)
        total, total_source = total_distance(frame, data, length)
        green_loss, loss_source = strategy.green_pit_loss(frame)
        weather = {
            k: (frame['weather'].get(k) if finite(frame['weather'].get(k)) else None) if frame.get('weather') else None
            for k in ('air_temperature', 'track_temperature', 'rainfall', 'humidity', 'wind_speed')
        }
        snapshot = {
            'race_id': race_id,
            'session_key': meta.get('session_key'),
            'meeting_key': meta.get('meeting_key'),
            'season': context.get('season') or meta.get('year'),
            'session_name': meta.get('session_name'),
            'mode': frame.get('mode', 'REPLAY'),
            'at': at,
            'phase': frame.get('phase'),
            'flag': frame.get('flag', 'UNKNOWN'),
            'total_laps': total,
            'distance_source': total_source,
            'completed_leader_laps': completed,
            'remaining_laps': max(0, total - completed) if total and completed is not None else None,
            'field_pace': field_pace,
            'rows': rows,
            'weather': weather,
            'pit_loss': green_loss,
            'pit_loss_source': loss_source,
            'length_km': length,
            'hazard': hazard or {'status': 'UNAVAILABLE'},
            'expected_field_count': max(context.get('expected_field_count', 0), len(rows)),
            'source': frame.get('source') or data.get('historical_provider', 'historical timing'),
            'live_health': frame.get('connection', {}).get('status') if frame.get('mode') == 'LIVE' else None,
            'connection_epoch': (
                frame.get('diagnostics', {}).get('last_transport_utc') if frame.get('mode') == 'LIVE' else None
            ),
            'data_age_seconds': frame.get('diagnostics', {}).get('data_age_seconds'),
            'cancelled': meta.get('is_cancelled') is True
            or any(
                'SESSION CANCELLED' in c.get('message', '').upper() or 'RACE CANCELLED' in c.get('message', '').upper()
                for c in controls
            ),
            'result_confirmation': frame.get('result_confirmation', {}),
            'prior': context.get('prior'),
        }
        n = len(rows)
        coverage = {
            'entered_drivers': snapshot['expected_field_count'],
            'modelled_drivers': len(active),
            'observed_paces': len(observed_paces),
            'observed_gaps': len([r for r in active if r.get('gap_source') == 'observed interval']),
            'missing_critical_inputs': sum(
                r.get('classification_state') == 'UNKNOWN'
                or r.get('classification_state') == 'ACTIVE'
                and any(r.get(k) is None for k in ('gap', 'pace', 'completed_laps'))
                or r.get('classification_state') == 'DNF'
                and r.get('completed_laps') is None
                for r in rows
            ),
            'fallback_drivers': sum(bool(r.get('fallbacks')) for r in rows),
        }
        snapshot['coverage'] = coverage
        # Cursor, telemetry, selected driver and receipt time do not cause jitter.
        content = {k: v for k, v in snapshot.items() if k not in ('at', 'data_age_seconds', 'result_confirmation')}
        snapshot['fingerprint'] = hashlib.sha256(
            json.dumps(content, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        ).hexdigest()
        return snapshot
