"""Regenerate the three vector figures from the supplied measurement files."""
from pathlib import Path
import argparse
import json
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle, Circle
import numpy as np
root = Path(__file__).resolve().parents[1]
data = root / 'reports/cross_game/data'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, default=data.parent / 'figures')
out = parser.parse_args().output
out.mkdir(parents=True, exist_ok=True)
navy, teal, red, grey = '#182f46', '#00695e', '#a33720', '#536679'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':navy,
                     'axes.labelcolor':navy,'xtick.color':grey,'ytick.color':grey,
                     'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
def save(fig, name):
    fig.savefig(out/(name+'.pdf'),bbox_inches='tight',pad_inches=.035,
                metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)

w=json.loads((data/'failure_walkthrough.json').read_text())
start=w['board'].replace(' / ',' ').split()
assert (w['chosen_cell'],w['teacher_cell'],start)==(3,4,list('OX..X..O.'))
fig,axes=plt.subplots(1,3,figsize=(6.2,1.92))
for ax,extra,high,title,note in zip(axes,[{}, {3:'X',7:'O'},{4:'X'}],
        [{3:red,4:teal},{4:red,9:red},{4:teal}],
        ['X to move','X plays 3, O plays 7','X plays 4 instead'],
        ['3 and 4 tie for first','O threatens 4 and 9','X can hold a draw']):
    ax.set(xlim=(-.08,3.08),ylim=(-.08,3.08),aspect='equal')
    ax.axis('off')
    for i,v in enumerate(start,1):
        x=(i-1)%3+.5
        y=2.5-(i-1)//3
        c=high.get(i,navy)
        if i in high:
            ax.add_patch(Rectangle((x-.47,y-.47),.94,.94,color=('#fce4db' if c==red else '#d7f1e9')))
        v=extra.get(i,v)
        if v=='X':
            for k in [-1,1]:
                ax.plot([x-.218,x+.218],[y+.218*k,y-.218*k],color=c,lw=2.3,solid_capstyle='round')
        elif v=='O':
            ax.add_patch(Circle((x,y),.261,ec=c,fc='none',lw=2.05))
        else:
            ax.text(x,y,str(i),ha='center',va='center',fontsize=11,weight='bold' if i in high else 'normal',color=high.get(i,grey))
    for k in (1,2):
        ax.plot([0,3],[k,k],color='#96a7b5',lw=.88)
        ax.plot([k,k],[0,3],color='#96a7b5',lw=.88)
    ax.set_title(title,weight='bold',fontsize=9.7,pad=4)
    ax.text(1.5,-.29,note,ha='center',va='top',color=grey,fontsize=9)
save(fig,'fork')

pairs=json.loads((data/'tictactoe_controlled.json').read_text())['matched_pairs']
fig,axes=plt.subplots(1,2,figsize=(6.25,2.03),gridspec_kw={'wspace':.56})
def sign(v):return (v>0)-(v<0)
for j,ax in enumerate(axes):
    def metric(x):
        return sum(t['reward']<0 for t in x['fixed_opponent_traces']) if j else x['exhaustive_outcome_errors']
    grid=np.zeros((3,3),dtype=int)
    for x in pairs:
        grid[1+sign(metric(x['ranking_ensemble'])-metric(x['squared_error_ensemble'])),1+sign(x['validation_delta_pp'])]+=1
    assert grid.sum()==36 and grid[2,2]==(11 if j else 3)
    ax.set(xlim=(0,3),ylim=(3,0))
    for r in range(3):
        for k in range(3):
            c=red if (r,k)==(2,2) else (teal if (r,k)==(0,2) else navy)
            val=grid[r,k]
            ax.add_patch(Rectangle((k,r),1,1,fc=c,alpha=(.08+.91*val/13) if val else .035))
            ax.text(k+.5,r+.5,str(val),color='white' if val>=8 else c,weight='bold',ha='center',va='center',size=11)
    for a in (1,2):
        ax.axhline(a,color='white',lw=2)
        ax.axvline(a,color='white',lw=2)
    ax.set_xticks([.5,1.5,2.5],['Lower','Equal','Higher'])
    ax.set_yticks([.5,1.5,2.5],['Fewer','Equal','More'])
    ax.set_xlabel('Validation agreement',labelpad=5)
    ax.tick_params(length=0,pad=5)
    ax.spines[:].set_visible(False)
    ax.set_title(['Outcome errors','Fixed-seat losses'][j],fontsize=10,weight='bold',pad=6)
save(fig,'pairs')

rows=json.loads((root/'outputs/tic_tac_toe/final_study/summary.json').read_text())['policies']
fig,ax=plt.subplots(figsize=(6.14,2.45))
for i,(seed,marker) in enumerate(zip([42,7,123],['o','s','^'])):
    group={r['method']:r for r in rows if r['seed']==seed}
    seq=[group[k] for k in ['priority','min_edit','common','retain']]
    ax.plot([r['nodes'] for r in seq],[r['collateral'] for r in seq],color='#b0bfca',lw=.95,zorder=1)
    for r,c in zip(seq,[red,teal,navy,teal]):
        ax.scatter(r['nodes'],r['collateral'],s=38,marker=marker,color=c,ec='white',lw=.5,zorder=3)
    ax.scatter([],[],marker=marker,color=grey,s=28,label='Seed '+str(seed))
for x,y,label,c in [(1500,393,'Priority',red),(1500,343,'Fewest edits',teal),
                    (1905,315,'Common',navy),(1820,51,'Retain',teal)]:
    ax.text(x,y,label,color=c,weight='bold',ha='left',va='center',size=9)
ax.set(xlim=(1290,2230),ylim=(-22,447),xticks=range(1300,2250,150),yticks=range(0,401,100),
       xlabel='Total tree nodes',ylabel='Optimal choices changed')
ax.grid(axis='y',color='#e1e8eb',lw=.7)
ax.spines[['left','bottom']].set_color('#a3afb8')
ax.legend(frameon=False,loc='lower left',fontsize=8.4,handletextpad=.4)
save(fig,'edits')
