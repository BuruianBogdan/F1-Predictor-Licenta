"""Repetă testul cu semințe aleatoare diferite și arată cât variază rezultatele unui model.

Exemplu: python scripts/models/check_stability.py --modele xgboost neural_network --iesire docs/evaluare/V3/stabilitate.csv
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

import _bootstrap
from evaluate_version import MODURI, PRINCIPALE, masoara_cursa
from ml.feature_engineering import FeatureEngineeringService
from ml.race_model import RaceMLModel

SEZOANE = (2022, 2023, 2024, 2025)


def testeaza(date, mod, nume, samanta):
    curse = []
    for sezon in SEZOANE:
        model = RaceMLModel(nume, seed=samanta).fit(date[date.season < sezon - 1], date[date.season == sezon - 1])
        curse += [masoara_cursa(c, model) for _, c in date[date.season == sezon].groupby('race_id', sort=False)]
    medii = pd.DataFrame([c for c in curse if c])[list(PRINCIPALE)].mean().to_dict()
    return {'mod': mod, 'model': nume, 'samanta': samanta, **medii}


def main():
    p = argparse.ArgumentParser(description='Verifică stabilitatea modelelor la sămânța aleatoare')
    p.add_argument('--modele', nargs='+', required=True)
    p.add_argument('--seminte', type=int, nargs='+', default=[1, 2, 3, 4, 5])
    p.add_argument('--iesire', type=Path)
    a = p.parse_args()
    servicii = FeatureEngineeringService()
    date = {mod: servicii.dataset(mod).sort_values(['date', 'race_id', 'driver_id']) for mod in MODURI}
    with ProcessPoolExecutor(max_workers=4) as executor:
        sarcini = [
            executor.submit(testeaza, date[mod], mod, nume, s) for mod in MODURI for nume in a.modele for s in a.seminte
        ]
        rezultat = pd.DataFrame([s.result() for s in sarcini])
    if a.iesire:
        a.iesire.parent.mkdir(parents=True, exist_ok=True)
        rezultat.to_csv(a.iesire, index=False)
    print(rezultat.groupby(['mod', 'model'])[list(PRINCIPALE)].agg(['min', 'mean', 'max']).round(3).T.to_string())


if __name__ == '__main__':
    main()
