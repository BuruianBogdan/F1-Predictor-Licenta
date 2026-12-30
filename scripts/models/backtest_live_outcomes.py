"""Reproducible archived event-time evaluation; no test-set tuning/calibration.

Training: eligible GP seasons 2019..2023 for pooled retirement exposure.
Evaluation: separate 2024/2026 archived races and Sprints. Publication latency and
later provider corrections are not reconstructed contemporaneous live logs.
"""

import _bootstrap
import argparse, copy, gzip, json, math, statistics, time
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone, timedelta
import numpy as np
from database.db import SessionLocal
from models.race import Race
from models.race_result import RaceResult
from models.driver import Driver
from models.analytics import SprintResult
from services.race_control.race_control_service import RaceControlService, TimingTimeline, time_extent, stamp
from services.race_control.race_strategy_service import RaceStrategyService
from services.race_control.outcome_service import LiveOutcomeProbabilityService
from services.race_control.outcome_features import OutcomeSettings
from services.race_control.outcome_simulation import RaceOutcomeSimulationEngine
from services.race_control.championship_projection import normalized
from data_sources.timing.timing_contract import utc_iso
from backtest_race_strategy import download

KEYS = '9506,9523,9531,9558,9574,9636,9644,9662,11731,11383,11388'
CUTS = (0.10, 0.25, 0.50, 0.75, 0.90)
MARKETS = ('win_probability', 'podium_probability', 'top10_probability', 'points_probability')


def metrics(samples):
    """Score the joint winner categorical distribution including no-winner mass.

    Archived evaluation races have a published winner, so the observed target
    for the extra category is zero. Keep the earlier benchmark unchanged.
    """
    if not samples:
        return {'samples': 0}
    top1 = top3 = 0
    brier = []
    loss = []
    bins = defaultdict(list)
    for probabilities, winner in samples:
        ranked = sorted((n for n, p in probabilities.items() if p > 0), key=lambda n: -probabilities[n])
        hit = bool(ranked and ranked[0] == winner)
        top1 += hit
        top3 += winner in ranked[:3]
        residual = max(0.0, 1.0 - sum(probabilities.values()))
        brier.append(sum((p - float(n == winner)) ** 2 for n, p in probabilities.items()) + residual**2)
        loss.append(-math.log(max(1e-12, probabilities.get(winner, 0))))
        confidence = probabilities[ranked[0]] if ranked else 0.0
        bins[min(9, int(confidence * 10))].append((confidence, float(hit)))
    ece = sum(
        len(v) / len(samples) * abs(statistics.mean(a for a, _ in v) - statistics.mean(b for _, b in v))
        for v in bins.values()
    )
    return {
        'samples': len(samples),
        'top1': top1 / len(samples),
        'top3': top3 / len(samples),
        'multiclass_brier': statistics.mean(brier),
        'log_loss': statistics.mean(loss),
        'top_label_ece_10_bins': ece,
        'includes_no_classified_winner_category': True,
    }


def binary_metrics(values):
    if not values:
        return {'samples': 0}
    p = np.array([x[0] for x in values])
    y = np.array([x[1] for x in values])
    brier = float(np.mean((p - y) ** 2))
    clip = np.clip(p, 1e-12, 1 - 1e-12)
    reliability = []
    for lower in range(10):
        mask = (p >= lower / 10) & (p < (lower + 1) / 10) if lower < 9 else (p >= 0.9)
        if mask.any():
            reliability.append(
                {
                    'lower': lower / 10,
                    'count': int(mask.sum()),
                    'mean_prediction': float(p[mask].mean()),
                    'event_frequency': float(y[mask].mean()),
                }
            )
    ece = sum(b['count'] / len(y) * abs(b['mean_prediction'] - b['event_frequency']) for b in reliability)
    from sklearn.metrics import roc_auc_score, average_precision_score

    return {
        'samples': len(y),
        'brier': brier,
        'log_loss': float(np.mean(-(y * np.log(clip) + (1 - y) * np.log(1 - clip)))),
        'ece_10_bins': ece,
        'reliability': reliability,
        'roc_auc': float(roc_auc_score(y, p)) if len(set(y)) == 2 else None,
        'pr_auc': float(average_precision_score(y, p)) if len(set(y)) == 2 else None,
        'false_positive_at_0_5': int(((p >= 0.5) & (y == 0)).sum()),
        'false_negative_at_0_5': int(((p < 0.5) & (y == 1)).sum()),
    }


def truths(data, rid):
    final = {int(r['driver_number']): r for r in data['events'].get('session_result', [])}
    targets = {}
    official = {}
    if rid:
        with SessionLocal() as db:
            model = SprintResult if data['meta']['session_name'] == 'Sprint' else RaceResult
            official_results = (
                db.query(model, Driver)
                .join(Driver, Driver.driver_id == model.driver_id)
                .filter(model.race_id == rid)
                .all()
            )
            for r, d in official_results:
                official[normalized(f'{d.forename} {d.surname}')] = (
                    r.to_dict() if hasattr(r, 'to_dict') else {'position': r.position, 'points': r.points}
                )
    for d in data['drivers']:
        raw = final.get(d['driver_number'])
        verified = official.get(normalized(d['name']))
        if raw is None:
            continue
        pos = verified.get('position') if verified else raw.get('position')
        points = verified.get('points') if verified else raw.get('points')
        dsq = raw.get('dsq') or verified and verified.get('status') in ('Disqualified', 'DSQ')
        dns = raw.get('dns') or verified and verified.get('status') in ('Did not start', 'DNS')
        eligible = not dsq and not dns
        top10 = float(eligible and pos is not None and pos <= 10)
        # Awarded points independently verify classification in a positive-points slot.
        if raw.get('dnf') and eligible and pos is not None and pos <= 10 and not points:
            laps = verified.get('laps') if verified else raw.get('number_of_laps')
            winner = next((v for v in official.values() if v.get('position') == 1), {})
            top10 = float(laps >= math.floor(winner['laps'] * 0.9)) if laps is not None and winner.get('laps') else None
        targets[d['driver_number']] = {
            'win_probability': float(eligible and pos == 1),
            'podium_probability': float(eligible and pos is not None and pos <= 3),
            'top10_probability': top10,
            'points_probability': float(points > 0) if points is not None else None,
        }
    return targets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--keys', default=KEYS)
    ap.add_argument('--download', action='store_true')
    ap.add_argument('--simulations', type=int, default=1800)
    ap.add_argument('--output', default='docs/evaluare/rapoarte-initiale/live-outcome-backtest.json')
    args = ap.parse_args()
    service = RaceControlService()
    model = LiveOutcomeProbabilityService(OutcomeSettings(simulations=args.simulations))
    records = []
    unavailable = []
    binary = defaultdict(list)
    wins = defaultdict(list)
    by_cut = defaultdict(lambda: defaultdict(list))
    wins_by_cut = defaultdict(lambda: defaultdict(list))
    runtimes = []
    diagnostics = []
    try:
        for key in map(int, args.keys.split(',')):
            data = service.load(key)
            file = service.cache_dir / 'backtesting' / f'{key}.json.gz'
            if data is None and file.exists():
                data = json.load(gzip.open(file, 'rt'))
            if data is None and args.download:
                data = download(key)
            if data is None:
                unavailable.append({'session_key': key, 'reason': 'No archive; use --download'})
                continue
            meta = data['meta']
            day = datetime.fromisoformat(meta['date_start']).date()
            rid = None
            with SessionLocal() as db:
                matches = (
                    db.query(Race)
                    .filter(
                        Race.season_year == day.year,
                        Race.date >= day - timedelta(days=1),
                        Race.date <= day + timedelta(days=1),
                    )
                    .all()
                )
                if len(matches) == 1:
                    rid = matches[0].race_id
            if rid:
                _, circuit = service.race_info(rid)
                meta['circuit_length_km'] = circuit.get('length_km')
            meta['year'] = day.year
            context = (
                model.context(rid, meta) if rid else {'season': day.year, 'expected_field_count': len(data['drivers'])}
            )
            hazard = model.hazard(day.year)
            targets = truths(data, rid)
            winner = next((n for n, t in targets.items() if t['win_probability']), None)
            if winner is None:
                unavailable.append({'session_key': key, 'reason': 'No final winner label'})
                continue
            start, end = time_extent(data)
            race_states = []
            # The scheduled two-hour archive window can include half an hour
            # after the chequered flag. Evaluation cuts span the actual race,
            # not that archive tail. Finish time selects evaluation instants
            # only; it is never inserted into a model input.
            finishes = [
                stamp(r.get('date'))
                for r in data['events'].get('race_control', [])
                if r.get('flag') == 'CHEQUERED' and stamp(r.get('date')) is not None and stamp(r['date']) > start
            ]
            if finishes:
                end = min(finishes)
            elif meta.get('terminal_finish'):
                end = meta['terminal_finish']
            for fraction in CUTS:
                at = start + (end - start) * fraction
                frame = TimingTimeline.frame(data, at, data['drivers'][0]['driver_number'])
                frame.update(
                    meta=meta, mode='REPLAY', source=data.get('historical_provider', 'OpenF1 historical archive')
                )
                frame['winner'] = None  # Final classification is never a prediction feature.
                frame = RaceStrategyService().enrich(
                    frame, data, meta.get('circuit_length_km') or 5.0, keep_internal=True
                )
                snapshot = model.builder.build(frame, data, rid, context, hazard)
                began = time.perf_counter()
                result = model.engine.run(snapshot)
                runtimes.append((time.perf_counter() - began) * 1000)
                methods = {}
                methods['race_outcome_v1'] = {
                    r['driver_number']: {k: r.get(k) for k in MARKETS} for r in result['predictions']
                }
                order = {r['driver_number']: r['position'] for r in frame['rows'] if r.get('position')}

                def order_markets(ranks):
                    slots = 8 if meta['session_name'] == 'Sprint' else 10
                    return {
                        n: {
                            'win_probability': float(p == 1),
                            'podium_probability': float(p <= 3),
                            'top10_probability': float(p <= 10),
                            'points_probability': float(p <= slots),
                        }
                        for n, p in ranks.items()
                    }

                if len(order) == len(data['drivers']):
                    methods['current_order'] = order_markets(order)
                leader = next((n for n, p in order.items() if p == 1), None)
                if leader:
                    methods['current_leader'] = {
                        d['driver_number']: {'win_probability': float(d['driver_number'] == leader)}
                        for d in data['drivers']
                    }
                known = [
                    r for r in snapshot['rows'] if r.get('pace') is not None and r.get('driver_number') is not None
                ]
                if len(known) == len(data['drivers']):
                    methods['clean_pace_order'] = order_markets(
                        {r['driver_number']: i + 1 for i, r in enumerate(sorted(known, key=lambda r: r['pace']))}
                    )
                old = frame['race_forecast']
                if old.get('status') == 'ESTIMATE':
                    methods['strategy_v1'] = {
                        r['driver_number']: {'win_probability': r['win_probability']} for r in old['predictions']
                    }
                for name, predictions in methods.items():
                    complete_win = all(predictions.get(n, {}).get('win_probability') is not None for n in targets)
                    if complete_win:
                        item = ({n: predictions[n]['win_probability'] for n in targets}, winner)
                        wins[name].append(item)
                        wins_by_cut[fraction][name].append(item)
                    for n, t in targets.items():
                        for market, value in t.items():
                            p = predictions.get(n, {}).get(market)
                            if p is not None and value is not None:
                                binary[name, market].append((p, value))
                                by_cut[fraction][name, market].append((p, value))
                records.append(
                    {
                        'session_key': key,
                        'season': day.year,
                        'session_name': meta['session_name'],
                        'circuit': meta.get('circuit_short_name'),
                        'race_id': rid,
                        'fraction': fraction,
                        'cutoff_utc': utc_iso(at),
                        'status': result['status'],
                        'coverage': result.get('coverage'),
                        'runtime_ms': runtimes[-1],
                        'flag': frame['flag'],
                        'weather_rainfall': snapshot['weather'].get('rainfall'),
                        'observed_retirements': sum(r['classification_state'] == 'DNF' for r in snapshot['rows']),
                        'targets': targets,
                        'methods': methods,
                        'snapshot_id': snapshot['fingerprint'],
                        'remaining_laps': snapshot['remaining_laps'],
                    }
                )
                race_states.append(snapshot)
            diagnostics.append(
                {
                    'session_key': key,
                    'winner': winner,
                    'strategy_excluded_candidates': sum(
                        len(r['methods'].get('strategy_v1', {})) < len(targets)
                        for r in records
                        if r['session_key'] == key
                    ),
                    'hazard_training': hazard,
                    'model_available_cutoffs': sum(
                        r['status'] in ('ESTIMATE', 'PARTIAL_INPUTS') for r in records if r['session_key'] == key
                    ),
                }
            )
        summary = {
            name: {
                'win': metrics(values),
                'binary': {market: binary_metrics(binary[name, market]) for market in MARKETS if binary[name, market]},
            }
            for name, values in wins.items()
        }
        for name in {key[0] for key in binary}:
            summary.setdefault(name, {'win': {'samples': 0}, 'binary': {}})
            for market in MARKETS:
                if binary[name, market]:
                    summary[name]['binary'][market] = binary_metrics(binary[name, market])
        for name in summary:
            summary[name]['cutoff_coverage'] = sum(
                any(v.get('win_probability') is not None for v in r['methods'].get(name, {}).values()) for r in records
            ) / (len(set(args.keys.split(','))) * len(CUTS))
            summary[name]['full_field_win_cutoff_coverage'] = summary[name]['win']['samples'] / (
                len(set(args.keys.split(','))) * len(CUTS)
            )
        matched = {}
        for name in summary:
            if name == 'race_outcome_v1':
                continue
            left = []
            right = []
            left_binary = defaultdict(list)
            right_binary = defaultdict(list)
            for record in records:
                targets = record['targets']
                a = record['methods'].get('race_outcome_v1', {})
                b = record['methods'].get(name, {})
                a = {int(n): v for n, v in a.items()}
                b = {int(n): v for n, v in b.items()}
                if all(
                    a.get(n, {}).get('win_probability') is not None and b.get(n, {}).get('win_probability') is not None
                    for n in targets
                ):
                    winner = next(n for n, t in targets.items() if t['win_probability'])
                    left.append(({n: a[n]['win_probability'] for n in targets}, winner))
                    right.append(({n: b[n]['win_probability'] for n in targets}, winner))
                for n, t in targets.items():
                    for market, y in t.items():
                        pa = a.get(n, {}).get(market)
                        pb = b.get(n, {}).get(market)
                        if pa is not None and pb is not None and y is not None:
                            left_binary[market].append((pa, y))
                            right_binary[market].append((pb, y))
            matched[name] = {
                'common_win_cutoffs': len(left),
                'outcome_win': metrics(left),
                'baseline_win': metrics(right),
                'binary': {
                    market: {
                        'outcome': binary_metrics(left_binary[market]),
                        'baseline': binary_metrics(right_binary[market]),
                    }
                    for market in MARKETS
                    if left_binary[market]
                },
            }
        report = {
            'verified_at': datetime.now(timezone.utc).isoformat(),
            'status': 'VERIFIED_HISTORICAL',
            'model_version': model.engine.version,
            'simulations': args.simulations,
            'seed': model.settings.seed,
            'training_seasons': [2019, 2023],
            'evaluation_seasons': sorted({r['season'] for r in records}),
            'calibration_status': 'NOT_VALIDATED',
            'calibration_performed': False,
            'test_set_tuning': False,
            'requested_sessions': len(set(args.keys.split(','))),
            'evaluated_sessions': len(diagnostics),
            'cutoffs': CUTS,
            'cutoff_definition': 'Fraction of actual elapsed race time from observed Session Started to chequered flag (terminal Session Finished fallback); race end chooses evaluation instants only, never a predictor.',
            'records': records,
            'metrics': summary,
            'metrics_by_progress': {
                str(f): {
                    name: {
                        market: binary_metrics(by_cut[f][name, market]) for market in MARKETS if by_cut[f][name, market]
                    }
                    for name in summary
                }
                for f in CUTS
            },
            'win_metrics_by_progress': {
                str(f): {name: metrics(wins_by_cut[f][name]) for name in summary} for f in CUTS
            },
            'matched_comparisons': matched,
            'session_diagnostics': diagnostics,
            'unavailable': unavailable,
            'runtime_ms': {
                'p50': statistics.median(runtimes) if runtimes else None,
                'p95': float(np.percentile(runtimes, 95)) if runtimes else None,
            },
            'limitations': [
                'Archived event timestamps are not original publication timestamps; later corrections remain possible.',
                'Pooled hazard trained on GP exposure transfers to Sprint as an uncalibrated per-lap assumption.',
                'No independent calibration split large enough for a calibration claim.',
                'Cutoffs within one race are correlated; AUC/reliability metrics are descriptive, not independent confidence evidence.',
                'Pre-race win-only prior is validated for availability but not used to fabricate a full ranking prior.',
                'Strategy v1 has only Win; missing candidates are not filled with zeros or counted as a complete joint distribution.',
                'Current order/leader and pace are deterministic one-hot baselines, not calibrated probabilistic models.',
            ],
        }
        output = _bootstrap.ROOT / args.output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
        print(
            json.dumps(
                {
                    'report': str(output),
                    'sessions': report['evaluated_sessions'],
                    'metrics': summary,
                    'runtime_ms': report['runtime_ms'],
                },
                indent=2,
            )
        )
    finally:
        model.close()


if __name__ == '__main__':
    main()
