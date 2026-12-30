"""Joint, full-field experimental Monte Carlo; all markets share one draw set."""

import math, time, hashlib, json
from dataclasses import asdict
import numpy as np
from services.race_control.race_strategy_service import LIFE, DEG, RaceStrategyService, finite
from services.race_control.championship_projection import points_table
from services.race_control.outcome_features import OutcomeSettings, null_prediction
from data_sources.timing.timing_contract import utc_iso


class RaceOutcomeSimulationEngine:
    version = 'race-outcome-v1'

    def __init__(self, settings=None):
        self.settings = settings or OutcomeSettings()
        self.configuration_id = hashlib.sha256(json.dumps(asdict(self.settings), sort_keys=True).encode()).hexdigest()[
            :16
        ]

    def unavailable(self, snapshot, status, note):
        return {
            'status': status,
            'mode': snapshot.get('mode'),
            'session_key': snapshot.get('session_key'),
            'model_version': self.version,
            'configuration_id': self.configuration_id,
            'model_type': 'MONTE_CARLO_EXPERIMENTAL',
            'calibration_status': 'NOT_VALIDATED',
            'feature_cutoff_utc': utc_iso(snapshot['at']),
            'generated_at_utc': utc_iso(time.time()),
            'snapshot_id': snapshot.get('fingerprint'),
            'coverage': snapshot.get('coverage', {}),
            'simulations': 0,
            'predictions': [null_prediction(r) for r in snapshot.get('rows', [])],
            'note': note,
        }

    def run(self, s):
        began = time.perf_counter()
        rows = s['rows']
        n = len(rows)
        active = [i for i, r in enumerate(rows) if r.get('classification_state') == 'ACTIVE']
        if s.get('phase') in ('WAITING', 'BREAK') and not (s.get('completed_leader_laps') or 0):
            return self.unavailable(s, 'WAITING_FOR_START', 'Waiting for observed race laps.')
        if (
            not n
            or any(r.get('classification_state') == 'UNKNOWN' or r.get('driver_number') is None for r in rows)
            or n < s['expected_field_count']
        ):
            return self.unavailable(
                s,
                'INSUFFICIENT_DATA',
                'Full starting field is not identified; unknown participants cannot be silently excluded.',
            )
        if len(active) < 1:
            return self.unavailable(
                s, 'PROVISIONAL_RESULT', 'No running candidates. Wait for a published classification.'
            )
        if not s['total_laps'] or s['remaining_laps'] is None or not s['field_pace'] or s['remaining_laps'] < 0:
            return self.unavailable(
                s, 'INSUFFICIENT_DATA', 'Race distance, completed laps or representative pace are missing.'
            )
        if s['remaining_laps'] == 0:
            return self.unavailable(
                s,
                'PROVISIONAL_RESULT',
                'Observed scheduled distance completed; waiting for a verified published classification.',
            )
        if s['coverage']['observed_paces'] < min(len(active), max(2, math.ceil(len(active) * 0.3))) or any(
            rows[i].get('pace') is None or rows[i].get('gap') is None or rows[i].get('completed_laps') is None
            for i in active
        ):
            return self.unavailable(
                s, 'INSUFFICIENT_DATA', 'Too little observed pace/gap coverage for a credible joint distribution.'
            )
        hazard = s['hazard']
        rate = hazard.get('rate_per_lap')
        if not finite(rate) or not 0 <= rate < 1:
            return self.unavailable(
                s,
                'MODEL_UNAVAILABLE',
                'An eligible empirical retirement baseline is not available; finish probabilities are not invented.',
            )
        table = points_table(s['season'], s['session_name'] == 'Sprint')
        points_known = table is not None
        draws = self.settings.simulations
        if not 100 <= draws <= 10000:
            return self.unavailable(s, 'ERROR', 'Invalid simulation count')
        rng = np.random.default_rng(self.settings.seed)
        remaining = max(1, min(500, int(s['remaining_laps'])))
        costs = np.full((draws, n), np.inf)
        laps = np.zeros((draws, n), dtype=int)
        alive = np.zeros((draws, n), dtype=bool)
        minimum_gap = min(rows[i]['gap'] for i in active)
        field = s['field_pace']
        known_ages = [rows[i].get('tyre_age') for i in active if finite(rows[i].get('tyre_age'))]
        length = s.get('length_km') or 5.0
        neutral = RaceStrategyService.pit_multiplier(s.get('flag', 'UNKNOWN'))
        stop_counts = np.zeros((draws, n), dtype=int)
        wet = bool(s['weather'].get('rainfall'))
        for i, r in enumerate(rows):
            state = r['classification_state']
            completed = r.get('completed_laps')
            if state in ('DSQ', 'DNS'):
                continue
            if state == 'DNF':
                if completed is None:
                    return self.unavailable(s, 'INSUFFICIENT_DATA', 'Completed laps of a retired driver are unknown.')
                laps[:, i] = int(completed)
                costs[:, i] = float(r.get('position') or n) * 0.001
                continue
            reliability = r.get('clean_laps', 0) / (r.get('clean_laps', 0) + self.settings.pace_prior_laps)
            pace = field + self.settings.pace_shrinkage * reliability * (r['pace'] - field)
            consistency = max(0.2, r['pace_consistency'] if finite(r.get('pace_consistency')) else 2.0)
            # Persisting between-draw pace uncertainty, not a random seed per request.
            pace_draw = pace + rng.normal(0, consistency / (math.sqrt(max(1, r.get('clean_laps', 0)))) * 0.35, draws)
            compound = r.get('compound')
            life = r.get('tyre_life') or LIFE.get(compound, 42.0) * 5 / max(3, length)
            life_draw = life * rng.lognormal(-0.5 * 0.15**2, 0.15, draws)
            age = r.get('tyre_age')
            age_draw = (
                np.full(draws, age)
                if finite(age)
                else np.full(draws, float(np.median(known_ages))) if known_ages else rng.uniform(0, 0.8 * life, draws)
            )
            deg = max(0, r['degradation'] if finite(r.get('degradation')) else DEG.get(compound, 0.035))
            deg_draw = np.full(draws, deg)
            base = pace_draw - deg * age_draw
            cumulative = np.full(draws, r['gap'] - minimum_gap + r.get('penalty_seconds', 0))
            if r.get('in_pit'):
                cumulative += max(0, s['pit_loss'] * neutral - r.get('pit_elapsed', 0))
                age_draw[:] = 0
            # Uncertain life / stop timing is an assumption, never actual future strategy.
            used = set(r.get('used_compounds', []))
            required = (
                s['session_name'] != 'Sprint'
                and not used.intersection({'INTERMEDIATE', 'WET'})
                and len(used.intersection({'SOFT', 'MEDIUM', 'HARD'})) < 2
            )
            for lap in range(remaining):
                stop = (age_draw >= life_draw * 0.82) & (remaining - lap > 3)
                if required and lap == remaining - 2:
                    stop |= stop_counts[:, i] == 0
                loss = s['pit_loss'] * (neutral if lap == 0 else 1.0)
                cumulative += np.where(stop, np.maximum(0, rng.normal(loss, 2.0, draws)), 0.0)
                stop_counts[:, i] += stop
                age_draw = np.where(stop, 0.0, age_draw)
                life_draw = np.where(
                    stop, LIFE['HARD' if remaining - lap > 25 else 'MEDIUM'] * 5 / max(3, length), life_draw
                )
                deg_draw = np.where(stop, DEG['HARD' if remaining - lap > 25 else 'MEDIUM'], deg_draw)
                cumulative += base + deg_draw * age_draw
                age_draw += 1
            noise = consistency * math.sqrt(remaining) * (1.5 if wet else 1.0) + 3 * len(r.get('fallbacks', []))
            costs[:, i] = cumulative + rng.normal(0, noise, draws)
            failure = rng.geometric(max(rate, 1e-12), draws) - 1 if rate else np.full(draws, remaining + 1)
            alive[:, i] = failure >= remaining
            laps[:, i] = np.where(alive[:, i], s['total_laps'], int(completed or 0) + np.minimum(failure, remaining))
        # Rank running finishers' elapsed times; estimate actual lapped classification.
        candidate_cost = np.where(alive, costs, np.inf)
        winner_cost = np.min(candidate_cost, axis=1)
        has_winner = np.isfinite(winner_cost)
        for i in active:
            deficits = np.floor(
                np.maximum(0, costs[:, i] - np.where(has_winner, winner_cost, costs[:, i])) / field
            ).astype(int)
            laps[:, i] = np.where(alive[:, i], np.maximum(0, s['total_laps'] - deficits), laps[:, i])
        excluded = np.array([r['classification_state'] in ('DSQ', 'DNS') for r in rows])
        winner_laps = np.max(np.where(alive, laps, 0), axis=1)
        classified = (
            (laps >= np.floor(0.9 * winner_laps)[:, None]) & (~excluded[None, :]) & (laps > 0) & has_winner[:, None]
        )
        # For equal completed laps, surviving finish time precedes an earlier retirement.
        retirement_tie = np.where(alive, 0.0, 1e9)
        order = np.lexsort(
            (np.broadcast_to(np.arange(n), (draws, n)), costs + retirement_tie, -laps, ~classified), axis=1
        )
        positions = np.argsort(order, axis=1) + 1
        positions = np.where(classified, positions, 0)
        # A confirmed earlier retirement cannot become a simulated future winner.
        valid_winner = has_winner & np.any((positions == 1) & alive, axis=1)
        positions[~valid_winner] = 0
        classified[~valid_winner] = False
        expected_points = np.zeros((draws, n))
        points_mask = np.zeros((draws, n), dtype=bool)
        if points_known:
            for p, value in enumerate(table, 1):
                expected_points += np.where(positions == p, value, 0)
            points_mask = expected_points > 0
        predictions = []
        for i, r in enumerate(rows):
            dist = {str(k): float(np.mean(positions[:, i] == k)) for k in range(1, n + 1)}
            dist['non_classified'] = float(np.mean(positions[:, i] == 0))
            cl = positions[:, i] > 0
            probabilities = {
                'win_probability': dist['1'],
                'podium_probability': float(np.mean(cl & (positions[:, i] <= 3))),
                'top10_probability': float(np.mean(cl & (positions[:, i] <= 10))),
                'points_probability': float(points_mask[:, i].mean()) if points_known else None,
            }
            predictions.append(
                {
                    **{k: r.get(k) for k in ('driver_number', 'code', 'name', 'team', 'color', 'position', 'entry_id')},
                    **probabilities,
                    'finish_probability': float(alive[:, i].mean()),
                    'classified_probability': float(cl.mean()),
                    'expected_position': float(positions[cl, i].mean()) if cl.any() else None,
                    'expected_points': (
                        float(expected_points[:, i].mean())
                        if points_known and not (2019 <= s['season'] <= 2024 and s['session_name'] != 'Sprint')
                        else None
                    ),
                    'position_distribution': dist,
                    'sampling_standard_error': {
                        k: math.sqrt(p * (1 - p) / draws) if p is not None else None for k, p in probabilities.items()
                    },
                    'input_state': 'PARTIAL_INPUTS' if r.get('fallbacks') or r.get('missing_fields') else 'OBSERVED',
                    'missing_fields': r.get('missing_fields', []),
                    'fallbacks': r.get('fallbacks', []),
                    'classification_state': r['classification_state'],
                }
            )
        partial = (
            any(r.get('fallbacks') or r.get('missing_fields') for r in rows) or 'assumption' in s['distance_source']
        )
        return {
            'status': 'PARTIAL_INPUTS' if partial else 'ESTIMATE',
            'mode': s['mode'],
            'session_key': s['session_key'],
            'meeting_key': s['meeting_key'],
            'model_version': self.version,
            'configuration_id': self.configuration_id,
            'model_type': 'MONTE_CARLO_EXPERIMENTAL',
            'calibration_status': 'NOT_VALIDATED',
            'feature_cutoff_utc': utc_iso(s['at']),
            'generated_at_utc': utc_iso(time.time()),
            'snapshot_id': s['fingerprint'],
            'simulations': draws,
            'seed': self.settings.seed,
            'coverage': {**s['coverage'], 'modelled_drivers': n},
            'predictions': predictions,
            'runtime_ms': (time.perf_counter() - began) * 1000,
            'no_classified_winner_probability': float(np.mean(~valid_winner)),
            'remaining_laps': s['remaining_laps'],
            'scheduled_laps': s['total_laps'],
            'distance_source': s['distance_source'],
            'source': s['source'],
            'hazard_model': s['hazard'],
            'prior_status': 'NOT_USED: no justified full-ranking mapping from win-only priors',
            'points_rule': 'FULL_DISTANCE_FINISH_SCENARIO',
            'points_table': table,
            'expected_points_note': (
                'Fastest-lap bonus winner is not simulated; expected points withheld for GP 2019–2024.'
                if 2019 <= s['season'] <= 2024 and s['session_name'] != 'Sprint'
                else None
            ),
            'note': 'Experimental joint finish simulation. Sampling error is not empirical model accuracy or calibration.',
            'assumptions': [
                'Future flags/weather/accidents are not forecast. Current flag affects immediate pit loss only.',
                'Pooled constant per-lap retirement hazard fitted on earlier seasons; no driver-specific or weather-conditioned causal claim.',
                'Relative observed pace is shrunk toward field pace; uncertain tyre life and stops are heuristic scenarios.',
                'A full scheduled/nominal distance is assumed; suspension/reduced-points scenarios are not predicted.',
                'All-retired/no-valid-running-winner draws are unclassified scenario mass, not forced normalized win probabilities.',
                'Expected position is conditional on classification. Top 10 refers to classified positions; Sprint points normally stop at P8.',
            ],
        }
