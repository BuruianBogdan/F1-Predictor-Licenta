"""Bounded, single-worker outcome scheduling shared by Race Control viewers."""

import atexit, copy, hashlib, json, threading, time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from database.db import SessionLocal
from models.race import Race
from models.race_result import RaceResult
from models.driver import Driver
from models.constructor import Constructor
from models.analytics import RaceEntry, PredictionRun
from services.race_control.outcome_features import OutcomeSettings, LiveOutcomeFeatureBuilder, null_prediction
from services.race_control.outcome_simulation import RaceOutcomeSimulationEngine
from data_sources.timing.timing_contract import utc_stamp, utc_iso


class LiveOutcomeProbabilityService:
    def __init__(self, settings=None):
        self.configuration_error = None
        try:
            self.settings = settings or OutcomeSettings.environment()
        except (ValueError, TypeError):
            self.settings = OutcomeSettings()
            self.configuration_error = 'Invalid LIVE_OUTCOME configuration'
        self.builder = LiveOutcomeFeatureBuilder(self.settings)
        self.engine = RaceOutcomeSimulationEngine(self.settings)
        self.lock = threading.RLock()
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix='race-outcome')
        self.cache = OrderedDict()
        self.pending = {}
        self.last = {}
        self.last_started = {}
        self.context_cache = {}
        self.hazards = {}
        self.metrics = {'cache_hits': 0, 'cache_misses': 0, 'computations': 0, 'reused_pending': 0, 'errors': 0}

    def context(self, race_id, meta):
        now = time.monotonic()
        context_key = (race_id, meta.get('session_key'), meta.get('session_name'), meta.get('date_start'))
        cached = self.context_cache.get(context_key)
        if cached and now - cached[0] < 60:
            return copy.deepcopy(cached[1])
        with SessionLocal() as db:
            race = db.get(Race, race_id)
            context = {'season': race.season_year if race else meta.get('year'), 'entrants': []}
            if race:
                entries = (
                    db.query(RaceEntry, Driver, Constructor)
                    .join(Driver, Driver.driver_id == RaceEntry.driver_id)
                    .join(Constructor, Constructor.constructor_id == RaceEntry.constructor_id)
                    .filter(RaceEntry.race_id == race_id)
                    .all()
                )
                context['entrants'] = [
                    {
                        'entry_id': e.driver_id,
                        'name': f'{d.forename} {d.surname}',
                        'code': d.code,
                        'team': c.name,
                        'color': None,
                    }
                    for e, d, c in entries
                ]
                context['expected_field_count'] = len(entries)
                start = utc_stamp(meta.get('date_start'))
                saved = (
                    db.query(PredictionRun)
                    .filter(PredictionRun.race_id == race_id, PredictionRun.kind.in_(['race', 'live_race', 'sprint']))
                    .all()
                )
                eligible = [
                    p
                    for p in saved
                    if not p.replay
                    and start is not None
                    and all(
                        utc_stamp(v) is not None and utc_stamp(v) < start
                        for v in (p.created_at, p.feature_cutoff, p.training_cutoff)
                    )
                    and (p.kind == 'sprint') == (meta.get('session_name') == 'Sprint')
                ]
                if eligible:
                    p = max(eligible, key=lambda p: utc_stamp(p.created_at))
                    context['prior'] = {
                        'id': p.id,
                        'created_at': p.created_at,
                        'feature_cutoff': p.feature_cutoff,
                        'training_cutoff': p.training_cutoff,
                        'status': 'ELIGIBLE_WIN_ONLY_NOT_USED_FOR_FULL_RANKING',
                    }
        with self.lock:
            self.context_cache[context_key] = (now, context)
            while len(self.context_cache) > 8:
                self.context_cache.pop(next(iter(self.context_cache)))
        return copy.deepcopy(context)

    def hazard(self, year):
        if not isinstance(year, int):
            return {'status': 'UNAVAILABLE', 'reason': 'Unknown season'}
        through = min(self.settings.training_through, year - 1)
        if through in self.hazards:
            return copy.deepcopy(self.hazards[through])
        failures = exposure = starters = 0
        race_ids = set()
        latest = None
        with SessionLocal() as db:
            records = (
                db.query(RaceResult, Race)
                .join(Race, Race.race_id == RaceResult.race_id)
                .filter(Race.season_year >= 2019, Race.season_year <= through, Race.results_verified == 1)
                .all()
            )
            for result, race in records:
                status = (result.status or '').lower()
                laps = result.laps
                if (
                    laps is None
                    or laps < 0
                    or not status
                    or status in ('disqualified', 'did not start', 'did not qualify', 'did not prequalify', 'withdrawn')
                ):
                    continue
                race_ids.add(race.race_id)
                starters += 1
                exposure += laps
                failures += int(status != 'finished' and not status.startswith('+'))
                latest = max(latest or '', race.start_at or str(race.date) + 'T00:00:00+00:00')
        value = {
            'status': 'EMPIRICAL_POOLED' if len(race_ids) >= 10 and exposure >= 1000 else 'UNAVAILABLE',
            'rate_per_lap': failures / exposure if exposure and len(race_ids) >= 10 else None,
            'failures': failures,
            'lap_exposure': exposure,
            'starters': starters,
            'races': len(race_ids),
            'training_seasons': [2019, through],
            'training_cutoff': latest,
            'fit_method': 'constant-hazard failures / completed car-lap exposure',
            'scope': 'GP historical pooled baseline transferred per lap to Sprint; no driver/weather-specific fit',
            'publication_latency_verified': False,
            'calibrated': False,
        }
        with self.lock:
            self.hazards[through] = value
        return copy.deepcopy(value)

    def prepare(self, race_id, frame, data):
        context = self.context(race_id, frame['meta'])
        hazard = self.hazard(context.get('season'))
        return self.builder.build(frame, data, race_id, context, hazard)

    def _hydrate(self, value, snapshot, status=None):
        result = copy.deepcopy(value)
        result['mode'] = snapshot['mode']
        result['requested_cutoff_utc'] = utc_iso(snapshot['at'])
        # Identical normalized feature content is safe at any cursor where it was rebuilt.
        if result.get('snapshot_id') == snapshot['fingerprint'] and status != 'STALE_INPUTS':
            result['feature_cutoff_utc'] = utc_iso(snapshot['at'])
        if status:
            result['status'] = status
        result['prediction_age_seconds'] = max(
            0, time.time() - (utc_stamp(result.get('generated_at_utc')) or time.time())
        )
        result['data_age_seconds'] = snapshot.get('data_age_seconds')
        result['performance'] = self.diagnostics()
        return result

    def final_result(self, s):
        confirmation = s.get('result_confirmation', {})
        classification = confirmation.get('classification', [])
        if (
            not confirmation.get('winner_confirmed')
            or not classification
            or confirmation.get('classification_complete') is not True
        ):
            return self.engine.unavailable(
                s, 'PROVISIONAL_RESULT', 'Session finished. Waiting for a complete verified published classification.'
            )
        final = {r['driver_number']: r for r in classification}
        predictions = []
        if len(final) != len(classification) or any(
            r.get('driver_number') is None or r['driver_number'] not in final for r in s['rows']
        ):
            return self.engine.unavailable(
                s, 'PROVISIONAL_RESULT', 'Published result does not yet identify every entered participant.'
            )
        for r in s['rows']:
            result = final.get(r['driver_number'])
            pos = result.get('classified_position') if result else None
            points = result.get('points') if result else None
            p = null_prediction(r)
            p.update(
                win_probability=float(pos == 1),
                podium_probability=float(pos is not None and pos <= 3),
                top10_probability=float(pos is not None and pos <= 10),
                points_probability=float(points > 0) if points is not None else None,
                expected_position=pos,
                expected_points=points,
                classified_probability=float(pos is not None),
                finish_probability=None,
                input_state='PUBLISHED_RESULT',
            )
            predictions.append(p)
        return {
            'status': 'FINAL_RESULT',
            'mode': s['mode'],
            'session_key': s['session_key'],
            'model_version': self.engine.version,
            'model_type': 'PUBLISHED_CLASSIFICATION',
            'calibration_status': 'NOT_APPLICABLE_RESULT',
            'feature_cutoff_utc': utc_iso(s['at']),
            'generated_at_utc': utc_iso(time.time()),
            'simulations': 0,
            'coverage': s['coverage'],
            'snapshot_id': s['fingerprint'],
            'predictions': predictions,
            'verification_scope': confirmation.get('verification_scope'),
            'source': confirmation.get('source'),
            'note': 'Verified published outcome, not a forecast. Historical latest-result scope does not establish publication at the replay cursor.',
        }

    def request(self, snapshot):
        s = snapshot
        group = (s.get('session_key'), s.get('meeting_key'), s.get('mode'))
        key = (*group, s['fingerprint'], self.engine.version, self.engine.configuration_id)
        if self.configuration_error:
            return self.engine.unavailable(s, 'MODEL_UNAVAILABLE', self.configuration_error)
        if s['session_name'] not in ('Race', 'Sprint'):
            return self.engine.unavailable(
                s, 'NOT_A_RACE', 'Race outcome probabilities apply only to the selected Grand Prix or Sprint.'
            )
        if s.get('cancelled') or s.get('result_confirmation', {}).get('status') == 'SESSION_CANCELLED':
            return self.engine.unavailable(s, 'SESSION_CANCELLED', 'Session cancelled; no race outcome forecast.')
        if s.get('phase') == 'FINISHED':
            return self.final_result(s)
        if s.get('phase') == 'WAITING' and not s.get('completed_leader_laps'):
            return self.engine.unavailable(
                s, 'WAITING_FOR_START', 'Waiting for the selected race to start and produce observed laps.'
            )
        if s.get('mode') == 'LIVE' and s.get('live_health') != 'LIVE':
            with self.lock:
                last = self.last.get(group)
            if last:
                return self._hydrate(last, s, 'STALE_INPUTS')
            return self.engine.unavailable(s, 'STALE_INPUTS', 'Waiting for fresh, dated timing from this session.')
        if s.get('phase') == 'SUSPENDED':
            return self.engine.unavailable(
                s,
                'PROVISIONAL_RESULT',
                'Red flag / suspended. Remaining race distance and restart are not forecast; wait for resumption.',
            )
        with self.lock:
            if key in self.cache:
                self.metrics['cache_hits'] += 1
                self.cache.move_to_end(key)
                return self._hydrate(self.cache[key], s)
            if key in self.pending:
                self.metrics['reused_pending'] += 1
            elif (
                len(self.pending) < self.settings.pending_limit
                and time.monotonic() - self.last_started.get(group, -1e10) >= self.settings.min_recompute_seconds
            ):
                self.metrics['cache_misses'] += 1
                self.last_started[group] = time.monotonic()
                immutable = copy.deepcopy(s)
                self.pending[key] = True

                def work():
                    try:
                        value = self.engine.run(immutable)
                    except Exception:
                        value = self.engine.unavailable(
                            immutable, 'ERROR', 'Outcome calculation failed; timing remains available.'
                        )
                        with self.lock:
                            self.metrics['errors'] += 1
                    with self.lock:
                        self.cache[key] = value
                        self.pending.pop(key, None)
                        self.metrics['computations'] += 1
                        while len(self.cache) > self.settings.cache_entries:
                            self.cache.popitem(last=False)
                        if value['status'] in ('ESTIMATE', 'PARTIAL_INPUTS'):
                            old = self.last.get(group)
                            if old is None or utc_stamp(value['feature_cutoff_utc']) >= utc_stamp(
                                old['feature_cutoff_utc']
                            ):
                                self.last[group] = value
                        while len(self.last) > 8:
                            self.last.pop(next(iter(self.last)))
                        while len(self.last_started) > 16:
                            self.last_started.pop(next(iter(self.last_started)))

                self.pool.submit(work)
            previous = self.last.get(group)
            if previous and (
                s['mode'] == 'LIVE' or (utc_stamp(previous.get('feature_cutoff_utc')) or float('inf')) <= s['at']
            ):
                value = self._hydrate(previous, s, 'COMPUTING')
                value['requested_snapshot_id'] = s['fingerprint']
                value['note'] = 'Computing current snapshot; displayed estimate is from the labelled earlier cutoff.'
                return value
        return self.engine.unavailable(
            s, 'COMPUTING', 'Computing this snapshot; timing and track updates remain independent.'
        )

    def diagnostics(self):
        with self.lock:
            return {
                **self.metrics,
                'cache_entries': len(self.cache),
                'cache_limit': self.settings.cache_entries,
                'pending': len(self.pending),
                'pending_limit': self.settings.pending_limit,
                'workers': 1,
            }

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)


outcome_service = LiveOutcomeProbabilityService()
atexit.register(outcome_service.close)
