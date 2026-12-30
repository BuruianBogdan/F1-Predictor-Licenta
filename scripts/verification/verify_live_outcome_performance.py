"""Reproducible draw-count/seed sensitivity, cache and worker measurements."""

import _bootstrap
import copy, json, statistics, time, tracemalloc
from pathlib import Path
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import numpy as np
from services.race_control.race_control_service import RaceControlService, TimingTimeline, time_extent
from services.race_control.race_strategy_service import RaceStrategyService
from services.race_control.outcome_features import OutcomeSettings
from services.race_control.outcome_service import LiveOutcomeProbabilityService
from services.race_control.outcome_simulation import RaceOutcomeSimulationEngine


def main():
    app = RaceControlService()
    data = app.load(11731)
    meta = {**data['meta'], 'circuit_length_km': app.race_info(209)[1]['length_km']}
    start, end = time_extent(data)
    at = datetime.fromisoformat('2026-10-04T09:14:40+00:00').timestamp()
    frame = TimingTimeline.frame(data, at, 3)
    frame.update(meta=meta, mode='REPLAY', source='OpenF1 historical archive')
    frame['winner'] = None
    RaceStrategyService().enrich(frame, data, meta['circuit_length_km'], keep_internal=True)
    model = LiveOutcomeProbabilityService(OutcomeSettings(min_recompute_seconds=0, cache_entries=8))
    context = model.context(209, meta)
    snapshot = model.builder.build(frame, data, 209, context, model.hazard(2026))
    runs = []
    try:
        for count in (1800, 5000):
            for seed in (42, 43, 44, 45, 46):
                engine = RaceOutcomeSimulationEngine(OutcomeSettings(simulations=count, seed=seed))
                began = time.perf_counter()
                p = engine.run(snapshot)
                assert p['status'] in ('ESTIMATE', 'PARTIAL_INPUTS'), p['status']
                runs.append(
                    {
                        'draws': count,
                        'seed': seed,
                        'elapsed_ms': (time.perf_counter() - began) * 1000,
                        'win': {r['code']: r['win_probability'] for r in p['predictions']},
                    }
                )
        began = time.perf_counter()
        result = model.request(snapshot)
        while result['status'] == 'COMPUTING':
            time.sleep(0.01)
            result = model.request(snapshot)
        warmup_ms = (time.perf_counter() - began) * 1000
        lat = []

        def view(i):
            began = time.perf_counter()
            model.request(snapshot)
            lat.append((time.perf_counter() - began) * 1000)

        with ThreadPoolExecutor(2) as pool:
            list(pool.map(view, range(40)))
        assert model.metrics['computations'] == 1
        tracemalloc.start()
        for i in range(12):
            s = {**snapshot, 'fingerprint': 'stress-' + str(i)}
            value = model.request(s)
            while value['status'] == 'COMPUTING':
                time.sleep(0.005)
                value = model.request(s)
        retained, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        assert len(model.cache) <= 8
        spread = {
            str(count): max(
                float(np.std([r['win'][code] for r in runs if r['draws'] == count])) for code in runs[0]['win']
            )
            for count in (1800, 5000)
        }
        report = {
            'status': 'VERIFIED_HISTORICAL',
            'verified_at': datetime.now(timezone.utc).isoformat(),
            'sample_session_key': 11731,
            'sample_cutoff_utc': datetime.fromtimestamp(at, timezone.utc).isoformat(),
            'draw_seed_runs': runs,
            'max_win_probability_seed_std': spread,
            'runtime_by_draws': {
                str(c): statistics.median(r['elapsed_ms'] for r in runs if r['draws'] == c) for c in (1800, 5000)
            },
            'cold_request_and_compute_ms': warmup_ms,
            'two_viewer_cache_ms_p50': statistics.median(lat),
            'two_viewer_cache_ms_p95': float(np.percentile(lat, 95)),
            'cache': model.diagnostics(),
            'traced_retained_bytes': retained,
            'traced_peak_bytes': peak,
            'default_choice': '1800 retained: larger draw count only reduces Monte Carlo sampling variance; no empirical calibration/improved model accuracy claim.',
            'live_validation': 'PENDING_LIVE_SESSION',
        }
        (_bootstrap.ROOT / 'docs/evaluare/rapoarte-initiale/live-outcome-performance.json').write_text(
            json.dumps(report, indent=2) + '\n'
        )
        print(json.dumps({k: v for k, v in report.items() if k != 'draw_seed_runs'}, indent=2))
    finally:
        model.close()


if __name__ == '__main__':
    main()
