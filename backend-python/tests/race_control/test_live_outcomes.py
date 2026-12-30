"""Synthetic model/protocol fixtures are not proof of upstream live availability."""

import copy, time, json, hashlib, threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import pytest
from services.race_control.outcome_features import OutcomeSettings, LiveOutcomeFeatureBuilder
from services.race_control.outcome_simulation import RaceOutcomeSimulationEngine
from services.race_control.outcome_service import LiveOutcomeProbabilityService
from data_sources.timing.timing_contract import utc_iso
from test_race_strategy import date, stamp, situation


def sample(n=12, year=2026, sprint=False):
    rows = [
        {
            'driver_number': i,
            'code': f'D{i}',
            'name': f'Driver {i}',
            'team': 'Fixture',
            'color': '#aabbcc',
            'position': i,
            'pace': 90.0 + i * 0.03,
            'pace_consistency': 0.2,
            'clean_laps': 8,
            'gap': (i - 1) * 10.0,
            'gap_source': 'observed interval',
            'completed_laps': 48,
            'lap_deficit': 0,
            'compound': 'HARD',
            'tyre_age': 2,
            'degradation': 0.02,
            'tyre_life': 55.0,
            'classification_state': 'ACTIVE',
            'missing_fields': [],
            'fallbacks': [],
            'in_pit': False,
            'penalty_seconds': 0,
            'used_compounds': ['SOFT', 'HARD'],
        }
        for i in range(1, n + 1)
    ]
    return {
        'race_id': 1,
        'session_key': 7,
        'meeting_key': 70,
        'season': year,
        'session_name': 'Sprint' if sprint else 'Race',
        'mode': 'REPLAY',
        'at': 1000.0,
        'phase': 'RUNNING',
        'flag': 'GREEN',
        'total_laps': 50,
        'completed_leader_laps': 48,
        'remaining_laps': 2,
        'distance_source': 'observed LapCount',
        'field_pace': 90.0,
        'rows': rows,
        'weather': {},
        'pit_loss': 24.0,
        'length_km': 5.0,
        'pit_loss_source': 'Fixture assumption',
        'hazard': {'rate_per_lap': 0.00001, 'status': 'VERIFIED_FIXTURE', 'training_seasons': [2019, 2023]},
        'expected_field_count': n,
        'source': 'VERIFIED_FIXTURE',
        'coverage': {'entered_drivers': n, 'observed_paces': n, 'missing_critical_inputs': 0, 'modelled_drivers': n},
        'fingerprint': 'fixture',
    }


def test_joint_probability_bounds_distribution_and_one_winner():
    result = RaceOutcomeSimulationEngine().run(sample())
    assert result['status'] == 'ESTIMATE' and len(result['predictions']) == 12
    for r in result['predictions']:
        assert 0 <= r['win_probability'] <= r['podium_probability'] <= r['top10_probability'] <= 1
        assert 0 <= r['points_probability'] <= 1
        assert sum(r['position_distribution'].values()) == pytest.approx(1.0)
    assert sum(r['win_probability'] for r in result['predictions']) + result[
        'no_classified_winner_probability'
    ] == pytest.approx(1.0)
    assert sum(r['podium_probability'] for r in result['predictions']) <= 3
    assert sum(r['top10_probability'] for r in result['predictions']) <= 10


@pytest.mark.parametrize('missing', ['gap', 'pace', 'completed_laps'])
def test_critical_missing_values_never_turned_to_zero(missing):
    s = sample()
    s['rows'][11][missing] = None
    p = RaceOutcomeSimulationEngine().run(s)
    assert p['status'] == 'INSUFFICIENT_DATA' and len(p['predictions']) == 12
    assert all(r['win_probability'] is None for r in p['predictions'])


@pytest.mark.parametrize('missing', ['tyre_age', 'compound', 'pace_consistency'])
def test_noncritical_missing_inputs_are_partial_and_keep_full_field(missing):
    s = sample()
    s['rows'][11][missing] = None
    s['rows'][11]['missing_fields'] = [missing]
    p = RaceOutcomeSimulationEngine().run(s)
    assert p['status'] == 'PARTIAL_INPUTS' and len(p['predictions']) == 12


def test_missing_weather_is_not_a_rain_forecast():
    p = RaceOutcomeSimulationEngine().run(sample())
    assert p['predictions'] and any('weather' in a.lower() for a in p['assumptions'])


@pytest.mark.parametrize('state', ['DSQ', 'DNS'])
def test_confirmed_exclusions_have_no_classified_markets(state):
    s = sample()
    s['rows'][0]['classification_state'] = state
    p = RaceOutcomeSimulationEngine().run(s)['predictions'][0]
    assert (
        p['win_probability'] == p['top10_probability'] == p['points_probability'] == 0
        and p['expected_position'] is None
    )


def test_retired_but_classified_can_score_and_cannot_win():
    s = sample()
    for r in s['rows'][10:]:
        r['classification_state'] = 'DNS'
    s['rows'][9].update(classification_state='DNF', completed_laps=48)
    r = RaceOutcomeSimulationEngine().run(s)['predictions'][9]
    assert r['win_probability'] == 0 and r['top10_probability'] > 0.99 and r['points_probability'] > 0.99
    s['rows'][9]['completed_laps'] = 30
    r = RaceOutcomeSimulationEngine().run(s)['predictions'][9]
    assert r['classified_probability'] == 0


def test_sprint_top10_differs_from_points_and_historic_sprint_table():
    s = sample(sprint=True)
    p = RaceOutcomeSimulationEngine().run(s)
    assert p['points_table'] == [8, 7, 6, 5, 4, 3, 2, 1]
    ninth = p['predictions'][8]
    assert ninth['top10_probability'] > 0.99 and ninth['points_probability'] < 0.01
    s['season'] = 2021
    assert RaceOutcomeSimulationEngine().run(s)['points_table'] == [3, 2, 1]


def test_gp_points_and_no_fastest_bonus_after_2024():
    p = RaceOutcomeSimulationEngine().run(sample())
    assert p['points_table'][0] == 25
    assert p['predictions'][0]['expected_points'] <= 25
    old = RaceOutcomeSimulationEngine().run(sample(year=2024))
    assert old['predictions'][0]['expected_points'] is None


def test_no_running_winner_draws_are_not_artificially_normalized():
    s = sample()
    s['hazard']['rate_per_lap'] = 0.99
    s['remaining_laps'] = 50
    p = RaceOutcomeSimulationEngine().run(s)
    assert p['no_classified_winner_probability'] > 0.9
    assert sum(r['win_probability'] for r in p['predictions']) < 0.1


def test_determinism_and_seed_uncertainty():
    s = sample()
    s['rows'][1]['gap'] = 0.1
    a = RaceOutcomeSimulationEngine().run(s)
    b = RaceOutcomeSimulationEngine().run(s)
    assert a['predictions'] == b['predictions']
    c = RaceOutcomeSimulationEngine(OutcomeSettings(seed=99)).run(s)
    assert abs(a['predictions'][0]['win_probability'] - c['predictions'][0]['win_probability']) < 0.1
    assert all('sampling_standard_error' in r for r in a['predictions'])


def test_unidentified_participant_refuses_subset_normalization():
    s = sample()
    s['rows'].append({'driver_number': None, 'name': 'Unknown', 'classification_state': 'UNKNOWN'})
    s['expected_field_count'] = 13
    p = RaceOutcomeSimulationEngine().run(s)
    assert p['status'] == 'INSUFFICIENT_DATA' and len(p['predictions']) == 13


def test_unavailable_hazard_does_not_assume_every_car_finishes():
    s = sample()
    s['hazard'] = {'status': 'UNAVAILABLE'}
    assert RaceOutcomeSimulationEngine().run(s)['status'] == 'MODEL_UNAVAILABLE'


def finish(service, s):
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        result = service.request(s)
        if result['status'] != 'COMPUTING':
            return result
        time.sleep(0.01)
    raise AssertionError('worker did not complete')


def test_cache_reuse_invalidation_bounded_and_concurrent_viewers():
    service = LiveOutcomeProbabilityService(OutcomeSettings(min_recompute_seconds=0, cache_entries=3))
    try:
        s = sample()
        first = finish(service, s)
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda _: service.request(s), range(40)))
        assert service.metrics['computations'] == 1 and service.metrics['cache_hits'] >= 40
        for i in range(5):
            s = {**s, 'fingerprint': str(i)}
            finish(service, s)
        assert len(service.cache) == 3 and service.metrics['computations'] == 6
    finally:
        service.close()


def test_stale_live_keeps_last_known_then_recomputes_on_reconnect():
    service = LiveOutcomeProbabilityService(OutcomeSettings(min_recompute_seconds=0))
    try:
        s = sample()
        s.update(mode='LIVE', live_health='LIVE')
        good = finish(service, s)
        s.update(live_health='STALE', at=1020)
        stale = service.request(s)
        assert stale['status'] == 'STALE_INPUTS' and stale['predictions'] == good['predictions']
        s.update(live_health='LIVE', fingerprint='reconnected')
        finish(service, s)
        assert service.metrics['computations'] == 2
    finally:
        service.close()


def test_replay_backward_never_returns_future_prediction_and_sessions_isolated():
    service = LiveOutcomeProbabilityService(OutcomeSettings(min_recompute_seconds=0))
    try:
        s = sample()
        finish(service, s)
        earlier = {**s, 'at': 500, 'fingerprint': 'earlier'}
        value = service.request(earlier)
        assert value['status'] == 'COMPUTING' and all(r['win_probability'] is None for r in value['predictions'])
        finish(service, earlier)
        different = {**s, 'session_key': 8, 'fingerprint': 'other'}
        value = service.request(different)
        assert value['session_key'] == 8 and all(r['win_probability'] is None for r in value['predictions'])
    finally:
        service.close()


@pytest.mark.parametrize('name', ['Practice 1', 'Practice 2', 'Practice 3', 'Qualifying', 'Sprint Qualifying'])
def test_other_sessions_are_not_race_outcome_models(name):
    service = LiveOutcomeProbabilityService()
    try:
        s = sample()
        s['session_name'] = name
        assert service.request(s)['status'] == 'NOT_A_RACE'
    finally:
        service.close()


def test_confirmed_result_provisional_and_cancelled_are_distinct():
    service = LiveOutcomeProbabilityService()
    try:
        s = sample()
        s['phase'] = 'FINISHED'
        assert service.request(s)['status'] == 'PROVISIONAL_RESULT'
        s['result_confirmation'] = {
            'winner_confirmed': True,
            'classification_complete': True,
            'classification': [
                {
                    'driver_number': r['driver_number'],
                    'classified_position': r['position'],
                    'points': 25 if r['position'] == 1 else 0,
                }
                for r in s['rows']
            ],
        }
        p = service.request(s)
        assert p['status'] == 'FINAL_RESULT' and p['predictions'][0]['win_probability'] == 1 and p['simulations'] == 0
        s['rows'].append({'driver_number': None, 'name': 'Unmapped entrant'})
        assert service.request(s)['status'] == 'PROVISIONAL_RESULT'
        s['rows'].pop()
        s['result_confirmation'] = {'status': 'SESSION_CANCELLED'}
        assert service.request(s)['status'] == 'SESSION_CANCELLED'
    finally:
        service.close()


def test_simulation_failure_returns_error_without_leaving_pending(monkeypatch):
    service = LiveOutcomeProbabilityService()
    try:
        monkeypatch.setattr(service.engine, 'run', lambda s: (_ for _ in ()).throw(ValueError('malformed fixture')))
        assert finish(service, sample())['status'] == 'ERROR' and not service.pending
    finally:
        service.close()


def test_feature_builder_filters_future_history_flags_penalties_and_missing_roster(situation):
    from services.race_control.race_strategy_service import RaceStrategyService

    frame, data = copy.deepcopy(situation)
    frame.update(
        meta={**data['meta'], 'year': 2026, 'session_key': 7, 'session_name': 'Race', 'circuit_length_km': 5},
        mode='REPLAY',
    )
    builder = LiveOutcomeFeatureBuilder()
    before = builder.build(frame, data, 1, {'season': 2026}, sample()['hazard'])
    assert before['coverage']['observed_paces'] == 3
    frame['_controls'].append({'date': date(900), 'message': 'CAR 63 (RUS) - 10 SECOND TIME PENALTY'})
    frame['_laps_by'][63].append(
        {'lap': 99, 'complete': True, 'date_start': date(900), 'date_end': date(995), 'time': 95}
    )
    data['events']['session_result'] = [{'driver_number': 63, 'position': 1}]
    data['public_state'] = {'LapCount': {'TotalLaps': 999}}  # A later merged keyframe is not a replay-time observation.
    after = builder.build(frame, data, 1, {'season': 2026}, sample()['hazard'])
    assert before['fingerprint'] == after['fingerprint']
    context = {'season': 2026, 'entrants': [{'name': 'Missing Participant', 'code': 'ZZZ', 'entry_id': 99}]}
    f = builder.build(frame, data, 1, context, sample()['hazard'])
    assert any(r['driver_number'] is None for r in f['rows'])


def test_same_snapshot_pending_job_is_shared_by_concurrent_viewers(monkeypatch):
    service = LiveOutcomeProbabilityService(OutcomeSettings(min_recompute_seconds=0))
    run = service.engine.run
    calls = []

    def slow(s):
        calls.append(1)
        time.sleep(0.15)
        return run(s)

    monkeypatch.setattr(service.engine, 'run', slow)
    try:
        with ThreadPoolExecutor(12) as pool:
            values = list(pool.map(lambda _: service.request(sample()), range(30)))
        assert all(v['status'] == 'COMPUTING' for v in values)
        finish(service, sample())
        assert calls == [1] and service.metrics['reused_pending'] >= 20
    finally:
        service.close()


def test_empirical_hazard_uses_only_prior_training_seasons_and_is_read_only(race_field):
    from database.db import SessionLocal
    from models.race_result import RaceResult

    service = LiveOutcomeProbabilityService()
    try:
        with SessionLocal() as db:
            before = [r.to_dict() for r in db.query(RaceResult).all()]
        h = service.hazard(2025)
        assert (
            h['training_seasons'] == [2019, 2023] and h['status'] == 'UNAVAILABLE'
        )  # Fixture has only 2025, no future training.
        with SessionLocal() as db:
            after = [r.to_dict() for r in db.query(RaceResult).all()]
        assert before == after
    finally:
        service.close()


def test_cancelled_metadata_and_missing_final_classification():
    service = LiveOutcomeProbabilityService()
    try:
        s = sample()
        s['cancelled'] = True
        assert service.request(s)['status'] == 'SESSION_CANCELLED'
        s['cancelled'] = False
        s['phase'] = 'FINISHED'
        s['result_confirmation'] = {'winner_confirmed': True}
        assert service.request(s)['status'] == 'PROVISIONAL_RESULT'
    finally:
        service.close()


def test_nan_and_unknown_season_do_not_produce_valid_fake_points():
    s = sample()
    s['hazard']['rate_per_lap'] = float('nan')
    assert RaceOutcomeSimulationEngine().run(s)['status'] == 'MODEL_UNAVAILABLE'
    s = sample(year=2027)
    p = RaceOutcomeSimulationEngine().run(s)
    assert all(r['points_probability'] is None for r in p['predictions'])


def test_invalid_model_configuration_does_not_disable_timing(monkeypatch):
    monkeypatch.setenv('LIVE_OUTCOME_SIMULATIONS', 'invalid')
    service = LiveOutcomeProbabilityService()
    try:
        assert service.request(sample())['status'] == 'MODEL_UNAVAILABLE'
    finally:
        service.close()


def test_field_spacing_fallback_is_labelled_and_does_not_remove_driver(situation):
    frame, data = copy.deepcopy(situation)
    frame.update(
        meta={**data['meta'], 'year': 2026, 'session_key': 7, 'session_name': 'Race', 'circuit_length_km': 5},
        mode='REPLAY',
    )
    frame['rows'][1]['gap'] = None
    frame['_laps_by'][63] = []
    value = LiveOutcomeFeatureBuilder().build(frame, data, 1, {'season': 2026}, sample()['hazard'])
    row = next(r for r in value['rows'] if r['driver_number'] == 63)
    assert (
        row['gap'] is not None and 'gap' in row['fallbacks'] and 'pace' in row['fallbacks'] and len(value['rows']) == 3
    )


def test_insufficient_pace_coverage_refuses_joint_percentages():
    s = sample()
    s['coverage']['observed_paces'] = 1
    p = RaceOutcomeSimulationEngine().run(s)
    assert p['status'] == 'INSUFFICIENT_DATA' and len(p['predictions']) == 12


def test_new_position_gap_pit_and_flag_change_feature_fingerprint(situation):
    frame, data = copy.deepcopy(situation)
    frame.update(
        meta={**data['meta'], 'year': 2026, 'session_key': 7, 'session_name': 'Race', 'circuit_length_km': 5},
        mode='REPLAY',
    )
    build = LiveOutcomeFeatureBuilder()
    base = build.build(frame, data, 1, {'season': 2026}, sample()['hazard'])
    for change in ({'gap': 2.0}, {'position': 4}, {'in_pit': True}, {'tyre_age': 0}):
        different = copy.deepcopy(frame)
        different['rows'][1].update(change)
        assert (
            build.build(different, data, 1, {'season': 2026}, sample()['hazard'])['fingerprint'] != base['fingerprint']
        )
    different = copy.deepcopy(frame)
    different['flag'] = 'SAFETY CAR'
    assert build.build(different, data, 1, {'season': 2026}, sample()['hazard'])['fingerprint'] != base['fingerprint']


def test_waiting_session_and_finished_distance_do_not_simulate_an_extra_lap():
    s = sample()
    s.update(remaining_laps=0, completed_leader_laps=50)
    assert RaceOutcomeSimulationEngine().run(s)['status'] == 'PROVISIONAL_RESULT'
    service = LiveOutcomeProbabilityService()
    try:
        s.update(mode='LIVE', phase='WAITING', completed_leader_laps=0, live_health='OFFLINE')
        assert service.request(s)['status'] == 'WAITING_FOR_START'
    finally:
        service.close()


def test_published_mechanical_retirement_below_ninety_percent_is_not_classified(race_field):
    from test_live_completion import publish, result_frame
    from services.race_control.official_results import confirm_result
    from models.weekend import WeekendSessionSnapshot
    from database.db import SessionLocal

    publish(72, '2025-04-15T12:00:00+00:00')
    with SessionLocal.begin() as db:
        s = db.query(WeekendSessionSnapshot).filter_by(race_id=72).one()
        rows = copy.deepcopy(s.data)
        rows[0].update(laps=50, status='Finished')
        rows[1].update(laps=10, status='Engine')
        s.data = rows
    result = confirm_result(72, result_frame(race_field), 'LIVE')
    assert result['classification'][1]['classified_position'] is None


def test_track_clear_ends_neutralisation_but_in_this_lap_does_not():
    from services.race_control.race_strategy_service import RaceStrategyService

    controls = [
        {'date': date(0), 'flag': 'GREEN', 'scope': 'Track'},
        {'date': date(10), 'category': 'SafetyCar', 'message': 'VIRTUAL SAFETY CAR DEPLOYED'},
        {'date': date(20), 'category': 'SafetyCar', 'message': 'VIRTUAL SAFETY CAR ENDING'},
        {'date': date(30), 'flag': 'CLEAR', 'scope': 'Track', 'message': 'TRACK CLEAR'},
    ]
    strategy = RaceStrategyService()
    strategy.build_flags(controls)
    assert strategy._flag_at([], stamp(date(25))) == 'VSC'
    assert strategy._flag_at([], stamp(date(31))) == 'CLEAR'


def test_only_one_remaining_active_car_still_has_retirement_risk():
    s = sample()
    s['coverage']['observed_paces'] = 1
    for r in s['rows'][1:]:
        r['classification_state'] = 'DNS'
    result = RaceOutcomeSimulationEngine().run(s)
    assert result['status'] == 'ESTIMATE'
    assert result['predictions'][0]['win_probability'] + result['no_classified_winner_probability'] == pytest.approx(1)


def test_disqualification_overrides_retirement_and_served_penalty_is_not_readded(situation):
    from services.race_control.outcome_features import confirmed_penalties

    controls = [
        {'date': date(10), 'message': 'CAR 63 (RUS) RETIRED'},
        {'date': date(20), 'message': 'CAR 63 (RUS) DISQUALIFIED'},
        {'date': date(30), 'message': 'CAR 63 (RUS) - 5 SECOND TIME PENALTY SERVED'},
    ]
    assert confirmed_penalties(controls, 63, stamp(date(800))) == (0.0, 'DSQ')
    f, d = copy.deepcopy(situation)
    f.update(
        meta={**d['meta'], 'year': 2026, 'session_key': 7, 'session_name': 'Race', 'circuit_length_km': 5},
        mode='REPLAY',
    )
    f['_controls'] += controls
    f['rows'][1]['condition'] = {'retired': True}
    value = LiveOutcomeFeatureBuilder().build(f, d, 1, {'season': 2026}, sample()['hazard'])
    assert next(r for r in value['rows'] if r['driver_number'] == 63)['classification_state'] == 'DSQ'
