import pytest

from database.db import SessionLocal
from models.race_result import RaceResult
from ml.feature_engineering import GRID_FEATURES, FeatureEngineeringService, GridUnavailableError
from services.predictions.prediction_service import PredictionService


def test_target_and_future_outcomes_cannot_change_pre_weekend_features(race_field):
    target = race_field['target']
    before = FeatureEngineeringService().build(target)['rows']
    probabilities = PredictionService().predict_race(target, persist=False)['predictions']
    with SessionLocal.begin() as s:
        for r in s.query(RaceResult).filter(RaceResult.race_id.in_([target, race_field['future']])).all():
            r.position = 13 - r.position
            r.points = 999
            r.status = 'Engine'
            r.grid = 1
            r.fastest_lap = '0:01.000'
            r.laps = 999
    after = FeatureEngineeringService().build(target)['rows']
    assert before == after
    assert probabilities == PredictionService().predict_race(target, persist=False)['predictions']


def test_grid_mode_uses_only_the_starting_place_from_the_target_race(race_field):
    target = race_field['target']
    before = FeatureEngineeringService().build(target, 'POST_GRID')['rows']
    with SessionLocal.begin() as s:
        for r in s.query(RaceResult).filter(RaceResult.race_id.in_([target, race_field['future']])).all():
            r.position = 13 - r.position
            r.points = 999
            r.status = 'Engine'
            r.fastest_lap = '0:01.000'
            r.laps = 999
    assert before == FeatureEngineeringService().build(target, 'POST_GRID')['rows']
    with SessionLocal.begin() as s:
        s.query(RaceResult).filter_by(race_id=target, driver_id=1).one().grid = 0
    after = FeatureEngineeringService().build(target, 'POST_GRID')['rows']
    changed = [a['features'] for a, b in zip(after, before) if a != b]
    assert len(changed) == 1
    assert changed[0]['pit_lane_start'] == 1 and changed[0]['grid_position'] == 12
    assert changed[0]['grid_places_lost'] == 11


def test_other_modes_never_receive_grid_features(race_field):
    for mode in ('PRE_WEEKEND', 'POST_QUALIFYING'):
        rows = FeatureEngineeringService().build(race_field['target'], mode)['rows']
        assert all(r['features']['grid_known'] == 0 and not set(GRID_FEATURES) & set(r['features']) for r in rows)


def test_grid_mode_is_refused_without_a_grid_and_in_the_app(race_field):
    with pytest.raises(ValueError, match='only available for model evaluation'):
        PredictionService().predict_race(race_field['target'], mode='POST_GRID', persist=False)
    with SessionLocal.begin() as s:
        s.query(RaceResult).filter_by(race_id=race_field['target']).delete()
    with pytest.raises(GridUnavailableError):
        FeatureEngineeringService().build(race_field['target'], 'POST_GRID')


def test_chronology_uses_dates_not_database_ids(race_field):
    frame = FeatureEngineeringService().build(race_field['target'])
    assert all(r['features']['races_started_before_target'] == 2 for r in frame['rows'])
    assert all(r['features']['qualifying_known'] == 0 and r['features']['grid_known'] == 0 for r in frame['rows'])


def test_dataset_target_is_label_only(race_field):
    from ml.feature_engineering import FEATURES

    assert not {'position', 'points', 'status', 'winner', 'podium', 'race_id', 'driver_id'} & set(FEATURES)
    data = FeatureEngineeringService().dataset()
    assert not data.empty
    assert (data.feature_cutoff.str[:10] < data.date).all()
