"""Măsoară acuratețea unei versiuni a modelului și o compară cu o versiune anterioară.

Exemple (din rădăcina proiectului):
    python scripts/models/evaluate_version.py --nume V1
    python scripts/models/evaluate_version.py --nume V2 --fata-de V1

Testarea este cronologică: pentru sezonul T se antrenează pe sezoanele până la T-2,
se calibrează pe T-1 și se testează pe T. Sezonul 2026 nu este folosit implicit,
fiind păstrat pentru verificarea finală.
"""

import argparse
import hashlib
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

import _bootstrap
from config import BASE_DIR
from ml.baseline import HeuristicBaselineModel
from ml.feature_engineering import FEATURES, GRID_FEATURES, FeatureEngineeringService
from ml.race_model import RaceMLModel
from ml.training import evaluate

IESIRE = BASE_DIR / 'docs' / 'evaluare'
MODURI = {
    'PRE_WEEKEND': 'Înainte de weekend',
    'POST_QUALIFYING': 'După calificări',
    'POST_GRID': 'După publicarea grilei',
}
MODELE = {
    'baseline': 'Formulă simplă',
    'logistic': 'Regresie logistică',
    'hist_gradient_boosting': 'Gradient boosting',
    'xgboost': 'XGBoost',
    'neural_network': 'Rețea neuronală',
}
REFERINTA = 'logistic'  # modelul folosit în aplicație
# nume intern: (descriere, este procent, valoarea mai mare este mai bună)
METRICI = {
    'castigator': ('Câștigător ghicit', True, True),
    'castigator_top3': ('Câștigătorul e în primii 3 preziși', True, True),
    'podium': ('Piloți de podium ghiciți', True, True),
    'top10': ('Piloți din top 10 ghiciți', True, True),
    'pozitie_exacta': ('Poziție exactă ghicită', True, True),
    'eroare_pozitie': ('Eroare medie de poziție (locuri)', False, False),
    'penalizare_probabilitate': ('Penalizare probabilitate (log loss)', False, False),
}
PRINCIPALE = ('castigator', 'castigator_top3', 'podium', 'top10', 'eroare_pozitie')


def masoara_cursa(cursa, model):
    """Compară predicția pentru o cursă cu rezultatul real."""
    coloane = [c for c in FEATURES + GRID_FEATURES if c in cursa]
    prob = model.predict([{'features': r} for r in cursa[coloane].to_dict('records')])
    real = cursa['position'].to_numpy()
    castigator = np.where(real == 1)[0]
    if len(castigator) != 1:
        return None
    castigator = int(castigator[0])
    ordine = np.argsort(-prob['win'], kind='stable')
    loc = np.argsort(ordine) + 1
    ordine_top10 = np.argsort(-prob['points'], kind='stable')
    top10_real = set(np.where(real <= 10)[0])
    return {
        'castigator': float(ordine[0] == castigator),
        'castigator_top3': float(castigator in ordine[:3]),
        'podium': len(set(ordine[:3]) & set(np.where(real <= 3)[0])) / 3,
        'top10': len(set(ordine_top10[:10]) & top10_real) / len(top10_real),
        'pozitie_exacta': float((loc == real).mean()),
        'eroare_pozitie': float(np.abs(loc - real).mean()),
        'penalizare_probabilitate': float(-np.log(max(prob['win'][castigator], 1e-12))),
    }


def ruleaza(sezoane):
    servicii = FeatureEngineeringService()
    randuri, amprente = [], {}
    for mod in MODURI:
        date = servicii.dataset(mod).sort_values(['date', 'race_id', 'driver_id'])
        etichete = date[date.season.isin(sezoane)][['date', 'driver_id', 'position']].to_csv(index=False)
        amprente[mod] = hashlib.sha256(etichete.encode()).hexdigest()
        for sezon in sezoane:
            antrenare, calibrare = date[date.season < sezon - 1], date[date.season == sezon - 1]
            test = date[date.season == sezon]
            if antrenare.empty or calibrare.empty or test.empty:
                raise SystemExit(f'Lipsesc date pentru sezonul de test {sezon}; sincronizează istoricul.')
            for nume in MODELE:
                model = HeuristicBaselineModel() if nume == 'baseline' else RaceMLModel(nume).fit(antrenare, calibrare)
                curse = []
                for _, cursa in test.groupby('race_id', sort=False):
                    masura = masoara_cursa(cursa, model)
                    if masura:
                        curse.append(
                            {'mod': mod, 'model': nume, 'sezon': int(sezon), 'data': cursa['date'].iloc[0], **masura}
                        )
                # Control încrucișat cu funcția de evaluare existentă a aplicației.
                control = evaluate(test, model)
                assert control['races'] == len(curse)
                assert np.isclose(control['top1_accuracy'], np.mean([c['castigator'] for c in curse]))
                assert np.isclose(control['position_mae'], np.mean([c['eroare_pozitie'] for c in curse]))
                randuri += curse
    if len(set(amprente.values())) != 1:
        raise SystemExit('Momentele predicției nu au fost testate pe aceleași rezultate.')
    rezultat = pd.DataFrame(randuri)
    # „date” conține aici grila, fiind ultimul moment evaluat.
    afectate = date[(date.grid_places_lost >= 5) | (date.pit_lane_start == 1)].date.unique()
    rezultat['cu_penalizari'] = rezultat.data.isin(afectate).astype(int)
    return rezultat, amprente


def interval(valori, repetari=10000):
    """Interval de încredere 95% prin bootstrap la nivel de cursă."""
    valori = np.asarray(valori, dtype=float)
    alegeri = np.random.default_rng(42).integers(0, len(valori), (repetari, len(valori)))
    return [float(x) for x in np.percentile(valori[alegeri].mean(axis=1), [2.5, 97.5])]


def formateaza(valoare, procent, semn=False):
    text = (
        f'{valoare * 100:+.1f}'
        if semn and procent
        else f'{valoare:+.3f}' if semn else f'{valoare * 100:.1f}%' if procent else f'{valoare:.3f}'
    )
    return (text + ' pp' if semn and procent else text).replace('.', ',')


def compara(nou, vechi):
    """Diferențe pereche: aceeași cursă, același model, două versiuni."""
    for coloana in ('mod', 'model'):
        comune = set(nou[coloana]) & set(vechi[coloana])
        nou, vechi = nou[nou[coloana].isin(comune)], vechi[vechi[coloana].isin(comune)]
    return diferente(nou, vechi, ['mod', 'model', 'data'])


def compara_grila(date):
    """Ce aduce grila: același model, aceeași cursă, cu și fără locul real de start."""
    cu, fara = date[date['mod'] == 'POST_GRID'], date[date['mod'] == 'POST_QUALIFYING']
    return diferente(cu, fara.assign(mod='POST_GRID'), ['mod', 'model', 'data'])


def compara_modele(date):
    """Diferențe pereche: aceeași cursă și versiune, fiecare model față de cel din aplicație."""
    referinta = date[date.model == REFERINTA].drop(columns='model')
    rezultat = []
    for model in MODELE:
        if model != REFERINTA:
            rezultat += diferente(date[date.model == model], referinta.assign(model=model), ['mod', 'model', 'data'])
    return rezultat


def diferente(nou, vechi, cheie):
    perechi = nou.merge(vechi, on=cheie, suffixes=('_nou', '_vechi'), validate='one_to_one')
    if not len(perechi) == len(nou) == len(vechi):
        raise SystemExit('Versiunile nu au fost testate pe aceleași curse.')
    rezultat = []
    for (mod, model), grup in perechi.groupby(['mod', 'model'], sort=False):
        for metrica in PRINCIPALE:
            _, _, mai_mare = METRICI[metrica]
            dif = grup[f'{metrica}_nou'] - grup[f'{metrica}_vechi']
            jos, sus = interval(dif)
            verdict = 'neconcludent'
            if jos > 0 or sus < 0:
                verdict = 'mai bine' if (jos > 0) == mai_mare else 'mai slab'
            rezultat.append(
                {
                    'mod': mod,
                    'model': model,
                    'metrica': metrica,
                    'diferenta': float(dif.mean()),
                    'interval': [jos, sus],
                    'verdict': verdict,
                }
            )
    return rezultat


def tabel_comparatie(titlu, comparatie):
    linii = [
        titlu,
        '',
        '„Neconcludent” înseamnă că diferența poate fi doar întâmplare (intervalul de 95% include zero). Verdictele nu sunt corectate pentru numărul mare de comparații.',
        '',
        '| Moment | Model | Ce măsurăm | Diferență | Interval 95% | Verdict |',
        '|---|---|---|---:|---:|---|',
    ]
    for r in comparatie:
        descriere, procent, _ = METRICI[r['metrica']]
        jos, sus = (formateaza(x, procent, True) for x in r['interval'])
        linii.append(
            f"| {MODURI[r['mod']]} | {MODELE[r['model']]} | {descriere} | {formateaza(r['diferenta'], procent, True)} | {jos} … {sus} | {r['verdict']} |"
        )
    return linii + ['']


def scrie_raport(nume, date, sezoane, comparatie, fata_de, intre_modele, grila):
    curse = date.groupby(['mod', 'model']).size().iloc[0]
    linii = [
        f'# Rezultate măsurate: {nume}',
        '',
        f'Test cronologic pe sezoanele {sezoane[0]}–{sezoane[-1]}, {curse} curse. Fișier generat de `scripts/models/evaluate_version.py`.',
        '',
    ]
    for mod, titlu in MODURI.items():
        parte = date[date['mod'] == mod]
        linii += [
            f'## {titlu}',
            '',
            '| Ce măsurăm | ' + ' | '.join(MODELE.values()) + ' |',
            '|---|' + '---:|' * len(MODELE),
        ]
        for metrica, (descriere, procent, _) in METRICI.items():
            linii.append(
                f'| {descriere} | '
                + ' | '.join(formateaza(parte[parte.model == m][metrica].mean(), procent) for m in MODELE)
                + ' |'
            )
        linii += [
            '',
            '**Câștigător ghicit, pe sezoane**',
            '',
            '| Sezon | ' + ' | '.join(MODELE.values()) + ' |',
            '|---|' + '---:|' * len(MODELE),
        ]
        for sezon in sezoane:
            linii.append(
                f'| {sezon} | '
                + ' | '.join(
                    formateaza(parte[(parte.model == m) & (parte.sezon == sezon)].castigator.mean(), True)
                    for m in MODELE
                )
                + ' |'
            )
        linii += ['', '**Interval de încredere 95% pentru câștigător ghicit**', '']
        for m, eticheta in MODELE.items():
            jos, sus = interval(parte[parte.model == m].castigator)
            linii.append(f'- {eticheta}: {formateaza(jos, True)} – {formateaza(sus, True)}')
        linii.append('')
    penalizari = date[date.cu_penalizari == 1].data.nunique()
    linii += tabel_comparatie('## Ce aduce grila, față de predicția după calificări', grila['toate'])
    linii += tabel_comparatie(
        f'## Ce aduce grila, numai în cele {penalizari} curse cu penalizări mari sau start de la boxe',
        grila['cu_penalizari'],
    )
    linii += tabel_comparatie(
        f'## Fiecare model față de {MODELE[REFERINTA].lower()} (modelul din aplicație)', intre_modele
    )
    if comparatie:
        linii += tabel_comparatie(f'## {nume} față de {fata_de}', comparatie)
    return '\n'.join(linii)


def main():
    p = argparse.ArgumentParser(description='Evaluează o versiune a modelului și o compară cu alta')
    p.add_argument('--nume', required=True, help='numele versiunii, de exemplu V1')
    p.add_argument('--fata-de', help='versiunea de reper pentru comparație')
    p.add_argument('--sezoane', type=int, nargs='+', default=[2022, 2023, 2024, 2025])
    p.add_argument('--suprascrie', action='store_true')
    a = p.parse_args()
    dosar = IESIRE / a.nume
    if (dosar / 'curse.csv').exists() and not a.suprascrie:
        raise SystemExit(f'{a.nume} există deja. Alege alt nume sau folosește --suprascrie.')
    date, amprente = ruleaza(sorted(a.sezoane))
    comparatie = None
    if a.fata_de:
        reper = json.loads((IESIRE / a.fata_de / 'metrici.json').read_text(encoding='utf-8'))
        comune = set(reper['amprenta_rezultate']) & set(amprente)
        if any(reper['amprenta_rezultate'][m] != amprente[m] for m in comune):
            raise SystemExit('Rezultatele reale de test diferă între versiuni; comparația nu ar fi corectă.')
        comparatie = compara(date, pd.read_csv(IESIRE / a.fata_de / 'curse.csv'))
    intre_modele = compara_modele(date)
    grila = {'toate': compara_grila(date), 'cu_penalizari': compara_grila(date[date.cu_penalizari == 1])}
    dosar.mkdir(parents=True, exist_ok=True)
    date.to_csv(dosar / 'curse.csv', index=False)
    medii = {
        mod: {m: {k: float(v) for k, v in g[list(METRICI)].mean().items()} for m, g in parte.groupby('model')}
        for mod, parte in date.groupby('mod')
    }
    (dosar / 'metrici.json').write_text(
        json.dumps(
            {
                'versiune': a.nume,
                'masurat_la': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                'sezoane': sorted(a.sezoane),
                'informatii_folosite': FEATURES,
                'informatii_grila': GRID_FEATURES,
                'amprenta_rezultate': amprente,
                'medii': medii,
                'fata_de': a.fata_de,
                'comparatie': comparatie,
                'intre_modele': intre_modele,
                'grila': grila,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding='utf-8',
    )
    raport = scrie_raport(a.nume, date, sorted(a.sezoane), comparatie, a.fata_de, intre_modele, grila)
    (dosar / 'rezultate.md').write_text(raport, encoding='utf-8')
    print(raport)


if __name__ == '__main__':
    main()
