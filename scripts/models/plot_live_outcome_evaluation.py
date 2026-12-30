"""Render measured reliability from the saved report; never fit calibration."""

import argparse, json, os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/tmp/f1-outcome-matplotlib')
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', default='docs/evaluare/rapoarte-initiale/live-outcome-backtest.json')
    args = ap.parse_args()
    report = json.loads((ROOT / args.report).read_text())
    markets = report['metrics']['race_outcome_v1']['binary']
    fig, axes = plt.subplots(2, 4, figsize=(15, 6.8), height_ratios=[3, 1], sharex='col', layout='constrained')
    for col, (key, title) in enumerate(
        zip(
            ('win_probability', 'podium_probability', 'top10_probability', 'points_probability'),
            ('Win', 'Podium', 'Classified Top 10', 'Points'),
        )
    ):
        metric = markets[key]
        bins = metric['reliability']
        x = [b['mean_prediction'] for b in bins]
        y = [b['event_frequency'] for b in bins]
        ax = axes[0, col]
        ax.plot([0, 1], [0, 1], '--', color='#8a8e94', linewidth=1, label='Perfect reliability')
        ax.plot(x, y, 'o-', color='#d9362b', linewidth=1.7, label='Raw experimental estimate')
        ax.set(
            xlim=(0, 1),
            ylim=(0, 1),
            title=f'{title}\nBrier {metric["brier"]:.3f} · ECE {metric["ece_10_bins"]:.3f}',
            ylabel='Observed event frequency' if col == 0 else None,
        )
        ax.grid(alpha=0.18)
        axes[1, col].bar([b['lower'] + 0.05 for b in bins], [b['count'] for b in bins], width=0.085, color='#405b7e')
        axes[1, col].set(xlabel='Estimated probability', ylabel='Count' if col == 0 else None)
        axes[1, col].grid(axis='y', alpha=0.18)
    axes[0, 0].legend(fontsize=7, loc='upper left')
    fig.suptitle(
        f'Race outcome v1: raw reliability · {report["evaluated_sessions"]} archived sessions\nRace cutoffs and driver labels are correlated. Descriptive evidence; calibration NOT VALIDATED.',
        fontsize=13,
    )
    destination = ROOT / 'docs/evaluare/rapoarte-initiale/LIVE_OUTCOME_RELIABILITY'
    fig.savefig(destination.with_suffix('.png'), dpi=180)
    fig.savefig(destination.with_suffix('.svg'))
    plt.close(fig)
    print(destination.with_suffix('.png'))


if __name__ == '__main__':
    main()
