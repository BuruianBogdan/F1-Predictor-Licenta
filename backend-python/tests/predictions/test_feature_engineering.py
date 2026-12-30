import numpy as np
import pandas as pd
import pytest
from datetime import datetime, timezone
from ml.feature_engineering import FEATURES, FeatureEngineeringService, is_finished
from ml.race_model import RaceMLModel, create_classifier
from services.predictions.prediction_service import PredictionService


def test_qualifying_available_only_in_correct_mode(race_field):
    service = FeatureEngineeringService()
    assert all(
        r['features']['qualifying_known'] == 1 for r in service.build(race_field['target'], 'POST_QUALIFYING')['rows']
    )
    with pytest.raises(ValueError, match='not available'):
        service.build(race_field['target'], 'POST_QUALIFYING', datetime(2025, 3, 2, tzinfo=timezone.utc))


def test_all_lapped_finishes_are_classified():
    assert is_finished('+2 Laps') and is_finished('+1 Lap') and is_finished('Finished')
    assert is_finished('Lapped')
    assert not any(is_finished(s) for s in ('Engine', 'Retired', 'Did not start', 'Disqualified', None))


@pytest.mark.parametrize('algorithm', ['logistic', 'hist_gradient_boosting', 'xgboost', 'neural_network'])
def test_every_algorithm_gives_coherent_and_repeatable_probabilities(algorithm):
    if algorithm == 'xgboost':
        pytest.importorskip('xgboost')
    rng = np.random.default_rng(0)

    def season():
        frame = pd.DataFrame(rng.normal(size=(200, len(FEATURES))), columns=FEATURES)
        order = np.concatenate(
            [np.argsort(np.argsort(block)) + 1 for block in np.split(frame[FEATURES[0]].to_numpy(), 10)]
        )
        return frame.assign(
            winner=(order == 1).astype(int), podium=(order <= 3).astype(int), points_finish=(order <= 10).astype(int)
        )

    fit, calibration, field = season(), season(), season()[FEATURES].to_numpy()[:20]
    first, second = (RaceMLModel(algorithm).fit(fit, calibration).predict_matrix(field) for _ in range(2))
    assert first['win'].sum() == pytest.approx(1)
    assert np.all(
        (0 <= first['win'])
        & (first['win'] <= first['podium'])
        & (first['podium'] <= first['points'])
        & (first['points'] <= 1)
    )
    assert np.allclose(first['win'], second['win'])


def test_unknown_algorithm_is_rejected():
    with pytest.raises(ValueError, match='Unknown algorithm'):
        create_classifier('inexistent')


def test_probabilities_are_coherent(race_field):
    response = PredictionService().predict_race(race_field['target'])
    assert response['historical_replay'] is True
    assert sum(p['win_probability'] for p in response['predictions']) == pytest.approx(1)
    for p in response['predictions']:
        assert 0 <= p['win_probability'] <= p['podium_probability'] <= p['points_probability'] <= 1
    assert response['prediction_run_id']
