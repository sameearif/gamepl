"""Plot matched candidates in native units without selecting a new winner."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'reports/cross_game/data'


def main():
    rows = json.loads((DATA / 'tictactoe_controlled.json').read_text())['matched_pairs']
    stats = dict(pairs=len(rows), ranking_fewer_errors=0, squared_fewer_errors=0,
                 equal_errors=0, ranking_higher_fidelity_more_errors=0,
                 ranking_higher_fidelity_more_fixed_losses=0)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.5))
    for seed, color in [(42, '#168D77'), (7, '#376899'), (123, '#BB7840')]:
        subset = [r for r in rows if r['seed'] == seed]
        x, y, z = [], [], []
        for r in subset:
            sq, rank = r['squared_error_ensemble'], r['ranking_ensemble']
            delta = rank['exhaustive_outcome_errors'] - sq['exhaustive_outcome_errors']
            losses = lambda p: sum(t['reward'] == -1 for t in p['fixed_opponent_traces'])
            dl = losses(rank) - losses(sq)
            x.append(r['validation_delta_pp']); y.append(delta); z.append(dl)
            stats['ranking_fewer_errors' if delta < 0 else 'squared_fewer_errors' if delta > 0 else 'equal_errors'] += 1
            stats['ranking_higher_fidelity_more_errors'] += r['validation_delta_pp'] > 0 and delta > 0
            stats['ranking_higher_fidelity_more_fixed_losses'] += r['validation_delta_pp'] > 0 and dl > 0
        axes[0].scatter(x, y, c=color, label=f'Seed {seed}', alpha=.7)
        axes[1].scatter(x, z, c=color, alpha=.7)
    for ax in axes:
        ax.axhline(0, color='gray', linewidth=.6); ax.axvline(0, color='gray', linewidth=.6)
        ax.set_xlabel('Ranking minus squared validation fidelity (pp)', fontsize=8)
        ax.grid(alpha=.15)
    axes[0].set_ylabel('Difference in outcome errors / 4,520 boards', fontsize=8)
    axes[1].set_ylabel('Difference in losses / two fixed seat traces', fontsize=8)
    axes[0].legend(fontsize=8)
    fig.suptitle('Tic-tac-toe: 36 matched-capacity objective comparisons', fontsize=12)
    fig.tight_layout()
    for suffix in ('png', 'svg'):
        fig.savefig(ROOT / f'reports/cross_game/figures/tictactoe_controls.{suffix}', dpi=180)
    (DATA / 'tictactoe_controlled_summary.json').write_text(json.dumps(stats, indent=2) + '\n')
    print(json.dumps(stats, indent=2))


if __name__ == '__main__':
    main()
