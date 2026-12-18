"""Build course-study tables, figures and a concrete policy failure walkthrough."""
import hashlib
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from gamepl.games.tic_tac_toe import parse_board
from gamepl.players.neural_player import NeuralPlayer
from gamepl.players.program_player import ProgramPlayer
from gamepl.research.features import feature_names, move_features

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/cross_game'
RUN = ROOT / 'outputs/tic_tac_toe/pl_study'


def save(fig,name):
    for ext in ('png','svg'):
        fig.savefig(OUT / f'figures/{name}.{ext}',dpi=180,bbox_inches='tight')
    plt.close(fig)


def path_details(tree,features,names):
    result=[]
    while 'feature' in tree:
        index=tree['feature']; left=features[index] <= tree['threshold']
        result.append(dict(feature=names[index],value=features[index],threshold=tree['threshold'],left=left))
        tree=tree['left'] if left else tree['right']
    return dict(path=result,leaf=tree['score'])


def main():
    r=json.loads((RUN/'results.json').read_text())
    selected=[next(c for c in r['candidates'] if c['path']==s['path']) for s in r['selected']]
    fig,ax=plt.subplots(1,2,figsize=(9,3.4))
    colors={'uniform':'#376899','neural_q_spread':'#168D77','exact_value_spread_privileged':'#BB7840'}
    labels={'uniform':'Uniform','neural_q_spread':'Neural Q spread','exact_value_spread_privileged':'Exact spread (privileged)'}
    for method,color in colors.items():
        rows=[c for c in selected if c['method']==method]
        ax[0].scatter([c['nodes'] for c in rows],[c['exhaustive_outcome_errors'] for c in rows],label=labels[method],c=color)
        ax[1].scatter([100*c['fidelity']['test'] for c in rows],[c['exhaustive_outcome_errors'] for c in rows],c=color)
        for c in rows:
            ax[0].annotate(str(c['seed']),(c['nodes'],c['exhaustive_outcome_errors']),fontsize=7,xytext=(3,4),textcoords='offset points')
    ax[0].set_xlabel('Selected tree nodes');ax[1].set_xlabel('Descriptive test action agreement (%)')
    for a in ax:a.set_ylabel('Outcome errors / 4,520 boards');a.grid(alpha=.2)
    ax[0].legend(fontsize=7);fig.tight_layout();save(fig,'q_weighting')
    fig,ax=plt.subplots(figsize=(7.5,3.5))
    for c in r['repairs']:
        original=next(x for x in selected if x['seed']==c['seed'] and x['method']=='uniform')
        ax.plot([original['nodes'],c['nodes']],[original['exhaustive_outcome_errors'],0],marker='o',label=f"Seed {c['seed']}")
    ax.set_xlabel('Tree nodes');ax.set_ylabel('Outcome errors / 4,520 boards')
    ax.legend();ax.grid(alpha=.2);fig.tight_layout();save(fig,'repair_cost')
    old=ROOT/'outputs/tic_tac_toe/first_run/teacher_seed_42'
    traces=json.loads((old/'05_behavior_checks/game_traces.json').read_text())['ranking_ensemble']
    trace=next(t for t in traces if t['first_nonlosing_to_losing_decision'] is not None)
    decision=trace['decisions'][trace['first_nonlosing_to_losing_decision']]
    board=parse_board(decision['board'])
    path=old/'03_readable_policies/ranking_ensemble/selected_program.json'
    program=json.loads(path.read_text());player=ProgramPlayer(program)
    teacher=NeuralPlayer.load(old/'01_neural_training/trained_neural_policy.pt','cpu')
    cells=[m-1 for m in decision['best_cells']]
    detail=dict(board=decision['board'],chosen_cell=player(board)+1,
        teacher_cell=teacher(board)+1,best_cells=decision['best_cells'],
        source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),decision=decision,trace=trace,
        trees={str(move+1):[path_details(t,move_features(board,move,program['features']),feature_names(program['features'])) for t in program['trees']] for move in [player(board),cells[0]]})
    (OUT/'data/failure_walkthrough.json').write_text(json.dumps(detail,indent=2)+'\n')
    fig,axes=plt.subplots(1,2,figsize=(8,3.3),gridspec_kw={'width_ratios':[1,1.5]})
    a=axes[0];a.set_xlim(0,3);a.set_ylim(0,3);a.set_aspect('equal');a.axis('off')
    for v in (1,2):a.plot([v,v],[0,3],c='#376899');a.plot([0,3],[v,v],c='#376899')
    for i,value in enumerate(board):
        x=i%3+.5;y=2.5-i//3
        if value:a.text(x,y,'X' if value==1 else 'O',ha='center',va='center',fontsize=25,color='#233D54')
        else:a.text(x,y,str(i+1),ha='center',va='center',fontsize=13,color='#168D77' if i in cells else '#BB5544')
    a.set_title('X to play; red cell 3 loses',fontsize=10)
    scores=player.scores(board);moves=[i for i,x in enumerate(board) if x==0]
    axes[1].bar([str(m+1) for m in moves],[scores[m] for m in moves],color=['#BB5544' if m==player(board) else '#168D77' for m in moves])
    axes[1].set_xlabel('Legal cell');axes[1].set_ylabel('Ensemble score')
    axes[1].set_title('Tie-breaking selects a losing move',fontsize=10)
    fig.tight_layout();save(fig,'failure_walkthrough')
    summary=dict(selected=[{k:c[k] for k in ('seed','method','depth','nodes','fidelity','exhaustive_outcome_errors','fixed_seat_losses')} for c in selected],
        repairs=[{k:c[k] for k in ('seed','original_nodes','nodes','fidelity','exhaustive_outcome_errors','compiled_action_mismatches')} for c in r['repairs']],
        teacher_cell=detail['teacher_cell'],chosen_cell=detail['chosen_cell'],best_cells=detail['best_cells'])
    (OUT/'data/pl_study_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__ == '__main__':main()
