"""Sklearn classifiers with sigmoid calibration on a later, disjoint season."""

import json
from functools import lru_cache
import numpy as np
import joblib
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, VotingClassifier
from sklearn.neural_network import MLPClassifier
from ml.feature_engineering import FEATURES, GRID_FEATURES
from config import MODEL_DIR
from services.catalog.season_service import parse_time


def create_classifier(algorithm, seed=42):
    """Setări alese înainte de testare; nu au fost ajustate pe sezoanele de test."""
    if algorithm == 'logistic':
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1500, C=0.2))
    if algorithm == 'hist_gradient_boosting':
        return HistGradientBoostingClassifier(max_iter=120, max_leaf_nodes=12, l2_regularization=5, random_state=seed)
    if algorithm == 'xgboost':
        # Import la cerere: aplicația poate rula fără acest pachet opțional.
        from xgboost import XGBClassifier

        return XGBClassifier(
            n_estimators=300,
            max_depth=3,
            learning_rate=0.03,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_weight=5,
            reg_lambda=5,
            random_state=seed,
            n_jobs=2,
            eval_metric='logloss',
        )
    if algorithm == 'neural_network':
        # Media a cinci rețele mici reduce dependența de inițializarea aleatoare.
        return VotingClassifier(
            [
                (
                    f'net{i}',
                    make_pipeline(
                        StandardScaler(),
                        MLPClassifier(
                            hidden_layer_sizes=(16,),
                            alpha=1.0,
                            learning_rate_init=0.005,
                            max_iter=600,
                            random_state=seed * 100 + i,
                        ),
                    ),
                )
                for i in range(5)
            ],
            voting='soft',
        )
    raise ValueError(f'Unknown algorithm: {algorithm}')


class RaceMLModel:
    def __init__(self, algorithm='logistic', seed=42):
        self.seed = seed
        self.algorithm = algorithm
        self.models = {}
        self.calibrators = {}
        self.metadata = {}
        self.features = FEATURES

    def fit(self, fit, calibration):
        self.features = FEATURES + [name for name in GRID_FEATURES if name in fit]
        for label in ('winner', 'podium', 'points_finish'):
            if fit[label].nunique() < 2 or calibration[label].nunique() < 2:
                raise ValueError('Both classes required for temporal fitting/calibration')
            model = create_classifier(self.algorithm, self.seed)
            model.fit(fit[self.features].to_numpy(), fit[label].to_numpy())
            raw = np.clip(model.predict_proba(calibration[self.features].to_numpy())[:, 1], 1e-6, 1 - 1e-6)
            calibrator = LogisticRegression(C=10, max_iter=1000).fit(
                np.log(raw / (1 - raw)).reshape(-1, 1), calibration[label].to_numpy()
            )
            self.models[label] = model
            self.calibrators[label] = calibrator
        return self

    def predict_matrix(self, x):
        probabilities = {}
        for label, key in [('winner', 'win'), ('podium', 'podium'), ('points_finish', 'points')]:
            raw = np.clip(self.models[label].predict_proba(x)[:, 1], 1e-6, 1 - 1e-6)
            probabilities[key] = self.calibrators[label].predict_proba(np.log(raw / (1 - raw)).reshape(-1, 1))[:, 1]
        # Winner is a mutually-exclusive field distribution. Evaluate AFTER this normalization.
        probabilities['win'] /= probabilities['win'].sum()
        probabilities['podium'] = np.maximum(probabilities['podium'], probabilities['win'])
        probabilities['points'] = np.maximum(probabilities['points'], probabilities['podium'])
        probabilities['score'] = probabilities['win']
        return probabilities

    def predict(self, rows):
        # Modelele salvate înainte de V4a nu au lista proprie de informații.
        features = getattr(self, 'features', FEATURES)
        return self.predict_matrix(np.array([[r['features'][f] for f in features] for r in rows], dtype=float))


@lru_cache(maxsize=16)
def _load(path, mtime):
    return joblib.load(path)


def load_for_cutoff(cutoff, mode='PRE_WEEKEND'):
    candidates = []
    for file in MODEL_DIR.glob(f'{mode.lower()}-*.json'):
        try:
            meta = json.loads(file.read_text())
            if parse_time(meta['training_cutoff']) < parse_time(cutoff):
                candidates.append((meta['training_cutoff'], file, meta))
        except (ValueError, KeyError):
            continue
    for _, meta_file, meta in sorted(candidates, reverse=True):
        file = meta_file.with_suffix('.joblib')
        if file.exists():
            model = _load(str(file), file.stat().st_mtime_ns)
            return model, meta
    return None, {
        'model_version': 'heuristic-baseline-v2',
        'training_cutoff': None,
        'reason': 'No temporally eligible trained artifact; explicit heuristic fallback',
    }
